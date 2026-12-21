"""Align display tokens to local word timestamps within locked shot boundaries."""
import json
import math
import re
import statistics
import subprocess
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

from .validation import read, validate

TOKEN = re.compile(r"(?i:\bRp\.?\s*\d+(?:\.\d{3})*(?:,\d{2})?)|(?:[A-Z]\.){2,}|[\w]+(?:[-’'][\w]+)*")
DIGITS = "nol satu dua tiga empat lima enam tujuh delapan sembilan".split()


def tokens(text):
    return TOKEN.findall(unicodedata.normalize("NFC", text))


def key(word):
    return word.casefold().replace(".", "").replace(" ", "")


def cardinal(n):
    if n < 10:
        return DIGITS[n]
    if n == 10:
        return "sepuluh"
    if n == 11:
        return "sebelas"
    if n < 20:
        return cardinal(n-10) + " belas"
    for unit, scale in [(10**12,"triliun"), (10**9,"miliar"), (10**6,"juta"),
                        (1000,"ribu"), (100,"ratus"), (10,"puluh")]:
        if n >= unit:
            head, tail = divmod(n, unit)
            phrase = "se"+scale if head == 1 and unit in (100,1000) else cardinal(head)+" "+scale
            return phrase + (" "+cardinal(tail) if tail else "")


def expand(word, aliases):
    plain = key(word)
    if plain in aliases:
        return aliases[plain]
    if re.fullmatch(r"[1-9]\d{0,14}|0",word):
        return cardinal(int(word)).split()
    money = re.fullmatch(r"rp(\d{1,15})(?:,(\d{2}))?", plain)
    if money:
        value, cents = money.groups()
        phrase = cardinal(int(value))+" rupiah"
        if cents and int(cents):
            phrase += " "+cardinal(int(cents))+" sen"
        return phrase.split()
    return [plain]


def interval(row):
    start, end = float(row["start"]), float(row["end"])
    if not (math.isfinite(end) and 0 <= start < end):
        raise ValueError("Interval kata tidak valid.")
    return start, end


def recognize(audio, model):
    from faster_whisper import WhisperModel
    import numpy as np
    path = Path(model).resolve(strict=True)
    if not all((path/name).is_file() for name in ("model.bin","tokenizer.json")):
        raise ValueError("Pilih direktori model CTranslate2 lokal lengkap dengan tokenizer.")
    engine = WhisperModel(str(path), device="cpu", compute_type="int8", local_files_only=True)
    decoded = subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(audio),"-map","0:a:0",
                              "-ar","16000","-ac","1","-f","f32le","-"],capture_output=True)
    if decoded.returncode or not decoded.stdout:
        raise ValueError("Audio tidak dapat didekode.")
    segments, _ = engine.transcribe(np.frombuffer(decoded.stdout,dtype="<f4"), language="id", word_timestamps=True)
    return [dict(text=w.word.strip(), start=w.start, end=w.end) for seg in segments for w in seg.words or [] if w.end>w.start]


def review_shot(beat, display, positions, candidates, origins, matcher, evidence_kind):
    """Describe textual differences. Estimated word timings are never evidence."""
    differences = []
    for op, a, b, c, d in matcher.get_opcodes():
        if op == "equal":
            continue
        kinds = {"replace": "different_wording", "delete": "expected_without_match", "insert": "extra_evidence"}
        item = {"kind": kinds[op]}
        if a < b:
            first, last = positions[a], positions[b - 1]
            item.update(expected=" ".join(display[first:last + 1]), first_index=first + 1, last_index=last + 1)
        if c < d:
            group = candidates[origins[c]:origins[d - 1] + 1]
            item.update(observed=" ".join(w["text"] for w in group),
                        observed_start=group[0]["start"], observed_end=group[-1]["end"])
        if op == "delete" and origins:
            # Include neighboring evidence, not a fabricated timestamp for the absent word.
            item["listen_from"] = candidates[origins[c - 1]]["start"] if c else beat["start"]
            item["listen_until"] = candidates[origins[c]]["end"] if c < len(origins) else beat["end"]
        differences.append(item)
    if not display:
        status = "no_expected_text"
    elif evidence_kind == "none":
        status = "not_tested"
    elif not origins:
        status = "no_word_evidence"
    elif differences:
        status = "needs_review"
    else:
        status = "consistent_with_evidence"
    return dict(shot=beat["id"], status=status, differences=differences if display and origins else [])


def align(timeline, evidence, review_kind=None, *, collect_cues=False):
    issues = validate(timeline)["errors"]
    if issues:
        raise ValueError(str(issues))
    data = json.loads(read(timeline))
    aliases = {key(k):[key(t) for t in tokens(v)] for k,v in data.get("pronunciations", {}).items()}
    if any(not seq for seq in aliases.values()):
        raise ValueError("Pelafalan alias kosong.")
    evidence = list(evidence)
    last = 0
    for item in evidence:
        start,end = interval(item)
        if start < last or item.get("source","recognized") not in ("recognized","manual"):
            raise ValueError("Bukti waktu harus berurutan, terpisah, dan berlabel valid.")
        last = end
    beats, result = [], []
    reviews = []
    cue_evidence = {}
    unused = {id(w): w for w in evidence} if review_kind else None
    for shot in data["shots"]:
        start,end = interval(shot)
        beats.append(dict(id=shot["id"],start=start,end=end))
        script = shot.get("vo",shot.get("line",""))
        words = tokens(script)
        expected = []
        positions = []
        for idx, word in enumerate(words):
            units = expand(word,aliases)
            expected.extend(units)
            if review_kind:
                positions.extend([idx] * len(units))
        candidates = [w for w in evidence if start <= w["start"] and w["end"] <= end]
        observed, origins = [], []
        for i,item in enumerate(candidates):
            for word in tokens(item["text"]):
                units = expand(word,aliases)
                observed.extend(units)
                origins.extend([i]*len(units))
        matcher = SequenceMatcher(None, expected, observed, autojunk=False)
        if review_kind:
            reviews.append(review_shot(beats[-1], words, positions, candidates, origins, matcher, review_kind))
            for item in candidates:
                unused.pop(id(item), None)
        matched = {}
        for a,b,count in matcher.get_matching_blocks():
            matched.update((a+j,b+j) for j in range(count))
        anchors = {}
        cursor = 0
        for i,word in enumerate(words):
            size = len(expand(word,aliases))
            indices = [matched.get(j) for j in range(cursor,cursor+size)]
            cursor += size
            if None in indices or indices != list(range(indices[0],indices[0]+size)):
                continue
            lo,hi = indices[0],indices[-1]
            # An ASR interval spanning multiple display words cannot time each word independently.
            if (lo and origins[lo-1]==origins[lo]) or (hi+1<len(origins) and origins[hi+1]==origins[hi]):
                continue
            group = candidates[origins[lo]:origins[hi]+1]
            source = "manual" if any(w.get("source")=="manual" for w in group) else "recognized"
            if collect_cues:
                reviewers = [w.get("reviewed_by") for w in group]
                confirmed = all(w.get("source") == "manual" and isinstance(who, str) and who.strip()
                                for w, who in zip(group, reviewers))
                if confirmed:
                    timing = dict(status="human_confirmed", reviewed_by=sorted({who.strip() for who in reviewers}))
                elif any(w.get("source") == "manual" for w in group):
                    timing = dict(status="needs_review")
                else:
                    timing = dict(status="asr_indicated")
                cue_evidence[(shot["id"], i + 1)] = timing
            anchors[i] = (group[0]["start"],group[-1]["end"],source)
        previous, left = -1,start
        for i,(right,stop,source) in [*anchors.items(),(len(words),(end,end,None))]:
            missing = i-previous-1
            for offset in range(missing):
                a = left+(right-left)*offset/missing
                b = left+(right-left)*(offset+1)/missing
                anchors_idx = previous+offset+1
                result.append(dict(shot=shot["id"],index=anchors_idx+1,text=words[anchors_idx],
                                   start=a,end=b,source="estimated" if b>a else "unresolved"))
            if source:
                result.append(dict(shot=shot["id"],index=i+1,text=words[i],start=right,end=stop,source=source))
            previous,left = i,stop
    counts = Counter(w["source"] for w in result)
    report = dict(recording_id=data["recording_id"], duration_seconds=beats[-1]["end"], beats=beats,
                words=result, counts=dict(counts), estimated_percent=100*counts["estimated"]/len(result) if result else 0)
    if collect_cues:
        report["graphic_cues"] = [
            dict(shot=w["shot"], word_index=w["index"], trigger=w["text"], graphic=w["text"],
                 start=w["start"] if w["source"] != "unresolved" else None,
                 end=w["end"] if w["source"] != "unresolved" else None,
                 cue_review=None,
                 timing_evidence=dict(start=w["start"], end=w["end"],
                                      **cue_evidence.get((w["shot"], w["index"]), {"status": w["source"]})))
            for w in result
        ]
    if review_kind:
        clear = bool(reviews) and all(s["status"] == "consistent_with_evidence" for s in reviews)
        status = "consistent_with_evidence" if clear and not unused else "needs_review"
        report["script_review"] = dict(
            evidence=review_kind, status="not_tested" if review_kind == "none" else status,
            shots=reviews, outside_shots=list(unused.values()),
            note="Perbandingan teks setelah normalisasi. Cocok bukan konfirmasi manusia. "
                 "Periksa perbedaan pada audio asli; jangan otomatis mengubah naskah atau media.")
    return report


def score(prediction, reference):
    if not reference.get("recording_id") or prediction["recording_id"] != reference["recording_id"]:
        raise ValueError("Identitas rekaman berbeda.")
    if reference.get("kind") not in ("human","synthetic") or not reference.get("provenance"):
        raise ValueError("Nyatakan jenis serta asal anotasi.")
    indexed = {(w["shot"],w["index"]):w for w in prediction["words"]}
    seen, errors = set(), {"start":[],"end":[]}
    excluded = Counter()
    for truth in reference["words"]:
        ident = truth["shot"],truth["index"]
        if ident in seen or ident not in indexed:
            raise ValueError(f"Identitas kata tidak cocok: {ident}")
        seen.add(ident)
        predicted = indexed[ident]
        if key(predicted["text"]) != key(truth["text"]):
            raise ValueError(f"Teks berbeda pada {ident}")
        interval(truth)
        if predicted["source"] in ("manual","unresolved"):
            excluded[predicted["source"]] += 1
            continue
        interval(predicted)
        for side in errors:
            errors[side].append(1000*abs(predicted[side]-truth[side]))
    def summary(values):
        if not values:
            return None
        return dict(median_ms=round(statistics.median(values),3),
                    p95_ms=round(sorted(values)[math.ceil(.95*len(values))-1],3))
    return dict(kind=reference["kind"],provenance=reference["provenance"],annotated=len(seen),
                total_words=len(indexed),scored=len(errors["start"]),excluded=dict(excluded),
                start=summary(errors["start"]),end=summary(errors["end"]),
                boundaries=summary(errors["start"]+errors["end"]))
