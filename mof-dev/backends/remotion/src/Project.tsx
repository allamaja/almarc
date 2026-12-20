import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Easing, Img, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame} from 'remotion';

// Bentuk props ditulis oleh mof/remotion_backend.py. Tidak ada merek, watermark, atau teks tetap di sini.
export type Overlay = {rect: [number, number, number, number]; color: string};
export type Shot = {
  id: string;
  from: number;
  duration: number;
  src: string;
  caption?: string;
  focus: [number, number];
  zoom: number;
  drift?: {zoom_to?: number; focus_to?: [number, number]};
  overlays: Overlay[];
};
export type ProjectProps = {
  fps: number;
  width: number;
  height: number;
  total: number;
  shots: Shot[];
  grade: {brightness: number; contrast: number; saturation: number};
  type: {size: number; position: [number, number]; reveal?: string; reveal_frames: number};
  brand: {ink: string; accent: string; fontFamily: string; fontFile?: string; fontName?: string};
};

export const defaultProps: ProjectProps = {
  fps: 30,
  width: 1080,
  height: 1920,
  total: 30,
  shots: [],
  grade: {brightness: 0, contrast: 1, saturation: 1},
  type: {size: 0.056, position: [0.055, 0.79], reveal_frames: 9},
  brand: {ink: 'FFFFFF', accent: '1F4E79', fontFamily: 'sans-serif'},
};

const ease = Easing.inOut(Easing.ease);

const useBrandFont = (brand: ProjectProps['brand']) => {
  const [handle] = useState(() => (brand.fontFile ? delayRender('memuat font profil') : null));
  useEffect(() => {
    if (handle === null || !brand.fontFile || !brand.fontName) {
      return;
    }
    new FontFace(brand.fontName, `url(${staticFile(brand.fontFile)})`)
      .load()
      .then((face) => {
        document.fonts.add(face);
        continueRender(handle);
      })
      .catch(() => continueRender(handle));
  }, [handle, brand.fontFile, brand.fontName]);
};

const ShotView: React.FC<{shot: Shot; p: ProjectProps}> = ({shot, p}) => {
  const frame = useCurrentFrame();
  const t = shot.duration > 1 ? Math.min(1, frame / (shot.duration - 1)) : 0;
  const e = ease(t);
  const drift = shot.drift;
  const zoom = drift?.zoom_to !== undefined ? shot.zoom + (drift.zoom_to - shot.zoom) * e : shot.zoom;
  const fx = drift?.focus_to ? shot.focus[0] + (drift.focus_to[0] - shot.focus[0]) * e : shot.focus[0];
  const fy = drift?.focus_to ? shot.focus[1] + (drift.focus_to[1] - shot.focus[1]) * e : shot.focus[1];
  const size = Math.max(1, Math.round(p.height * p.type.size));
  const pad = Math.max(2, Math.floor(size / 4));
  const opacity = p.type.reveal === 'fade'
    ? interpolate(frame, [0, Math.max(1, p.type.reveal_frames)], [0, 1], {extrapolateRight: 'clamp'})
    : 1;
  const {brightness, contrast, saturation} = p.grade;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{overflow: 'hidden', filter: `brightness(${1 + brightness}) contrast(${contrast}) saturate(${saturation})`}}>
        <Img
          src={staticFile(shot.src)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            objectPosition: `${fx * 100}% ${fy * 100}%`,
            transformOrigin: `${fx * 100}% ${fy * 100}%`,
            transform: `scale(${zoom})`,
          }}
        />
        {shot.overlays.map((o, i) => (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: `${o.rect[0] * 100}%`,
              top: `${o.rect[1] * 100}%`,
              width: `${o.rect[2] * 100}%`,
              height: `${o.rect[3] * 100}%`,
              background: `#${o.color}`,
            }}
          />
        ))}
      </AbsoluteFill>
      {shot.caption ? (
        <div
          style={{
            position: 'absolute',
            left: p.type.position[0] * p.width - pad,
            top: p.type.position[1] * p.height - pad,
            padding: pad,
            background: `#${p.brand.accent}`,
            color: `#${p.brand.ink}`,
            fontFamily: p.brand.fontFamily,
            fontSize: size,
            lineHeight: 1.1,
            whiteSpace: 'pre',
            opacity,
          }}
        >
          {shot.caption}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

export const Project: React.FC<ProjectProps> = (p) => {
  useBrandFont(p.brand);
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {p.shots.map((shot) => (
        <Sequence key={shot.id} from={shot.from} durationInFrames={shot.duration}>
          <ShotView shot={shot} p={p} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
