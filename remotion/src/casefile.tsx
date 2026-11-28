/**
 * Case-file graphics — SURAAGNAMA's visual signature.
 *
 * Five restrained, reusable investigation graphics that SHOW what the
 * narrator is saying (never new claims): a document being read, a timeline,
 * a numbered clue tag, a witness/record quote and a theory verdict stamp.
 * Each lives ~5 s over dimmed footage, enters on the spoken cue word and
 * leaves before the next idea.
 *
 * Devanagari safety: no per-letter animation, no negative letter-spacing,
 * lineHeight >= 1.25 (see fonts.ts). Words reveal as whole words.
 */
import React from 'react';
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {stackFor} from './fonts';

export type CaseGraphicData = {
  type?: string;
  title?: string;
  lines?: string[];
  source?: string;
  date?: string;
  number?: number;
  verdict?: string;
  events?: {date: string; label: string}[];
  start?: number;
  duration?: number;
};

const INK = '#1C1B19';
const PAPER = '#EEE7D7';
const PAPER_EDGE = '#D9CFB8';
const RED = '#B3261E';
const AMBER = '#FFB020';
const GREEN = '#2E7D4F';

const serif = () => stackFor('NotoSerifDevanagari');
const sans = () => stackFor('Mukta');
const mono = () => stackFor('CourierPrime');
const hand = () => stackFor('Kalam');

const VERDICT_COLOR: Record<string, string> = {
  'पुष्टि': GREEN,
  'मज़बूत': GREEN,
  'अनुमान': '#A66A00',
  'कमज़ोर': '#A66A00',
  'विवादित': RED,
  'टूटी': RED,
};

/** shared in/out envelope + dimmed, slightly blurred backdrop */
const useEnvelope = (total: number) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = spring({frame, fps, config: {damping: 18, stiffness: 120, mass: 0.8}});
  const out = interpolate(frame, [total - 10, total], [1, 0],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return {frame, fps, enter, out};
};

const Backdrop: React.FC<{opacity: number; children: React.ReactNode}> = ({opacity, children}) => (
  <AbsoluteFill style={{opacity}}>
    <AbsoluteFill style={{
      backgroundColor: 'rgba(4,6,10,0.52)',
      backdropFilter: 'blur(5px)',
      WebkitBackdropFilter: 'blur(5px)',
    }} />
    {children}
  </AbsoluteFill>
);

/** whole-word reveal: Devanagari-safe "typing" */
const Words: React.FC<{text: string; startFrame: number; perWord?: number;
  style?: React.CSSProperties}> = ({text, startFrame, perWord = 3, style}) => {
  const frame = useCurrentFrame();
  const words = String(text || '').split(/\s+/).filter(Boolean);
  return (
    <span style={style}>
      {words.map((w, i) => {
        const o = interpolate(frame, [startFrame + i * perWord, startFrame + i * perWord + 5],
          [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
        return <span key={i} style={{opacity: o}}>{w}{i < words.length - 1 ? ' ' : ''}</span>;
      })}
    </span>
  );
};

const Stamp: React.FC<{text: string; at: number; size: number; rotate?: number}> = ({
  text, at, size, rotate = -9}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (!text) return null;
  const pop = spring({frame: frame - at, fps, config: {damping: 11, stiffness: 210, mass: 0.6}});
  const color = VERDICT_COLOR[text] ?? RED;
  return (
    <div style={{
      opacity: frame >= at ? 0.92 : 0,
      transform: `rotate(${rotate}deg) scale(${interpolate(pop, [0, 1], [1.9, 1])})`,
      border: `${Math.round(size * 0.09)}px solid ${color}`,
      borderRadius: size * 0.16, color, padding: `${size * 0.12}px ${size * 0.42}px`,
      fontFamily: sans(), fontWeight: 800, fontSize: size, lineHeight: 1.25,
      mixBlendMode: 'multiply',
    }}>{text}</div>
  );
};

// ── 1. Document: a record being read ───────────────────────────────────
const DocumentCard: React.FC<{g: CaseGraphicData; total: number; s: number}> = ({g, total, s}) => {
  const {frame, enter, out} = useEnvelope(total);
  const highlight = interpolate(frame, [16, 34], [0, 1],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const y = interpolate(enter, [0, 1], [90 * s, 0]);
  const title = g.title || '';
  return (
    <Backdrop opacity={out * Math.min(enter * 1.4, 1)}>
      <AbsoluteFill style={{alignItems: 'center', paddingTop: 92 * s}}>
        <div style={{
          width: 1040 * s, minHeight: 520 * s, backgroundColor: PAPER,
          backgroundImage: `linear-gradient(180deg, rgba(255,255,255,0.35), rgba(0,0,0,0.04)),
            radial-gradient(ellipse at 20% 0%, rgba(120,90,40,0.10), transparent 60%)`,
          border: `${2 * s}px solid ${PAPER_EDGE}`,
          boxShadow: '0 40px 90px rgba(0,0,0,0.7)',
          transform: `translateY(${y}px) rotate(${interpolate(enter, [0, 1], [-3, -1.2])}deg)`,
          padding: `${44 * s}px ${64 * s}px`, color: INK, position: 'relative',
        }}>
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline',
            borderBottom: `${2 * s}px solid ${INK}`, paddingBottom: 12 * s}}>
            <div style={{fontFamily: sans(), fontWeight: 800, fontSize: 30 * s, color: RED,
              lineHeight: 1.3}}>केस फ़ाइल · अभिलेख</div>
            <div style={{fontFamily: mono(), fontWeight: 700, fontSize: 26 * s}}>
              {g.date ? `DATED ${g.date}` : 'RECORD'}
            </div>
          </div>
          <div style={{marginTop: 30 * s, position: 'relative', display: 'inline-block'}}>
            <div style={{position: 'absolute', left: -8 * s, right: -8 * s, top: '18%',
              height: '68%', backgroundColor: 'rgba(255,196,0,0.55)',
              transformOrigin: 'left center', transform: `scaleX(${highlight})`}} />
            <div style={{position: 'relative', fontFamily: serif(), fontWeight: 700,
              fontSize: 58 * s, lineHeight: 1.32}}>{title}</div>
          </div>
          {(g.lines || []).map((ln, i) => (
            <div key={i} style={{marginTop: 18 * s, fontFamily: serif(), fontSize: 38 * s,
              lineHeight: 1.45}}>
              <Words text={ln} startFrame={26 + i * 18} />
            </div>
          ))}
          {g.source ? (
            <div style={{marginTop: 34 * s, fontFamily: mono(), fontSize: 26 * s,
              opacity: interpolate(frame, [30, 40], [0, 0.85],
                {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
              {`SOURCE: ${g.source}`}
            </div>
          ) : null}
          <div style={{position: 'absolute', right: 56 * s, bottom: 46 * s}}>
            <Stamp text={g.verdict || ''} at={46} size={50 * s} />
          </div>
        </div>
      </AbsoluteFill>
    </Backdrop>
  );
};

// ── 2. Timeline: dated sequence, drawn left to right ───────────────────
const Timeline: React.FC<{g: CaseGraphicData; total: number; s: number}> = ({g, total, s}) => {
  const {frame, fps, enter, out} = useEnvelope(total);
  const events = (g.events || []).slice(0, 5);
  const n = Math.max(events.length, 2);
  const lineW = 1520 * s;
  const step = 16;
  const drawn = interpolate(frame, [6, 6 + step * (n - 1) + 8], [0, 1],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Backdrop opacity={out * Math.min(enter * 1.4, 1)}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center',
        paddingBottom: 170 * s}}>
        {g.title ? (
          <div style={{fontFamily: sans(), fontWeight: 800, fontSize: 44 * s, color: 'white',
            marginBottom: 70 * s, lineHeight: 1.3, textShadow: '0 4px 14px rgba(0,0,0,0.9)'}}>
            {g.title}
          </div>
        ) : null}
        <div style={{position: 'relative', width: lineW, height: 260 * s}}>
          <div style={{position: 'absolute', left: 0, top: 130 * s, height: 4 * s,
            width: lineW, backgroundColor: 'rgba(255,255,255,0.18)'}} />
          <div style={{position: 'absolute', left: 0, top: 130 * s, height: 4 * s,
            width: lineW * drawn, backgroundColor: AMBER,
            boxShadow: `0 0 ${18 * s}px rgba(255,176,32,0.6)`}} />
          {events.map((ev, i) => {
            const x = (lineW * i) / (n - 1);
            const at = 8 + i * step;
            const p = spring({frame: frame - at, fps, config: {damping: 14, stiffness: 160}});
            const last = i === events.length - 1;
            const pulse = last ? 1 + 0.12 * Math.sin((frame - at) / 4) * (frame > at ? 1 : 0) : 1;
            return (
              <div key={i} style={{position: 'absolute', left: x, top: 0,
                transform: 'translateX(-50%)', width: 300 * s, textAlign: 'center',
                opacity: Math.min(p * 1.3, 1)}}>
                <div style={{fontFamily: mono(), fontWeight: 700, fontSize: 40 * s,
                  color: AMBER, height: 100 * s, display: 'flex', alignItems: 'flex-end',
                  justifyContent: 'center', paddingBottom: 6 * s,
                  textShadow: '0 3px 10px rgba(0,0,0,0.9)'}}>{ev.date}</div>
                <div style={{margin: `${12 * s}px auto 0`, width: 26 * s, height: 26 * s,
                  borderRadius: '50%', backgroundColor: last ? AMBER : '#0B0F16',
                  border: `${4 * s}px solid ${AMBER}`,
                  transform: `scale(${interpolate(p, [0, 1], [0.2, 1]) * pulse})`}} />
                <div style={{marginTop: 22 * s, fontFamily: sans(), fontWeight: 650,
                  fontSize: 32 * s, color: 'white', lineHeight: 1.32,
                  textShadow: '0 3px 10px rgba(0,0,0,0.95)'}}>{ev.label}</div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </Backdrop>
  );
};

// ── 3. Clue tag: the counter made physical ─────────────────────────────
const ClueTag: React.FC<{g: CaseGraphicData; total: number; s: number}> = ({g, total, s}) => {
  const {frame, fps, enter, out} = useEnvelope(total);
  const swing = spring({frame, fps, config: {damping: 7, stiffness: 70, mass: 1}});
  const rot = interpolate(swing, [0, 1], [-24, -4]);
  return (
    <Backdrop opacity={out * Math.min(enter * 1.4, 1)}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center',
        paddingBottom: 150 * s}}>
        <div style={{transformOrigin: '50% -40px', transform: `rotate(${rot}deg)`,
          position: 'relative'}}>
          <div style={{position: 'absolute', left: '50%', top: -120 * s, width: 3 * s,
            height: 130 * s, backgroundColor: '#C9B79A', transform: 'translateX(-50%)'}} />
          <div style={{
            width: 640 * s, padding: `${52 * s}px ${50 * s}px ${44 * s}px`,
            backgroundColor: '#D8B98A',
            backgroundImage: 'linear-gradient(160deg, rgba(255,255,255,0.25), rgba(0,0,0,0.08))',
            clipPath: 'polygon(12% 0, 88% 0, 100% 14%, 100% 100%, 0 100%, 0 14%)',
            boxShadow: '0 30px 70px rgba(0,0,0,0.7)', color: INK, textAlign: 'center',
          }}>
            <div style={{margin: '0 auto', width: 34 * s, height: 34 * s, borderRadius: '50%',
              backgroundColor: 'rgba(0,0,0,0.55)', border: `${5 * s}px solid #EFE2C7`}} />
            <div style={{marginTop: 22 * s, fontFamily: mono(), fontWeight: 700,
              fontSize: 30 * s, letterSpacing: 4 * s, color: RED}}>EVIDENCE</div>
            <div style={{fontFamily: sans(), fontWeight: 800, fontSize: 96 * s,
              lineHeight: 1.2}}>{`सुराग #${g.number ?? ''}`}</div>
            <div style={{marginTop: 10 * s, fontFamily: hand(), fontWeight: 700,
              fontSize: 46 * s, lineHeight: 1.35,
              opacity: interpolate(frame, [14, 24], [0, 1],
                {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>{g.title}</div>
          </div>
        </div>
      </AbsoluteFill>
    </Backdrop>
  );
};

// ── 4. Quote: what the record / witness actually said ──────────────────
const QuoteCard: React.FC<{g: CaseGraphicData; total: number; s: number}> = ({g, total, s}) => {
  const {frame, enter, out} = useEnvelope(total);
  const x = interpolate(enter, [0, 1], [-60 * s, 0]);
  return (
    <Backdrop opacity={out * Math.min(enter * 1.4, 1)}>
      <AbsoluteFill style={{justifyContent: 'center', paddingLeft: 200 * s,
        paddingRight: 260 * s, paddingBottom: 160 * s}}>
        <div style={{transform: `translateX(${x}px)`, borderLeft: `${8 * s}px solid ${AMBER}`,
          paddingLeft: 48 * s}}>
          <div style={{fontFamily: serif(), fontSize: 150 * s, color: AMBER, lineHeight: 0.8,
            height: 80 * s}}>“</div>
          <div style={{fontFamily: serif(), fontWeight: 600, fontSize: 58 * s, color: 'white',
            lineHeight: 1.42, textShadow: '0 4px 16px rgba(0,0,0,0.9)'}}>
            <Words text={(g.lines || [])[0] || ''} startFrame={8} perWord={3} />
          </div>
          {g.source ? (
            <div style={{marginTop: 30 * s, fontFamily: mono(), fontWeight: 700,
              fontSize: 28 * s, color: 'rgba(255,255,255,0.8)',
              opacity: interpolate(frame, [26, 36], [0, 1],
                {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
              {`— ${g.source}${g.date ? `, ${g.date}` : ''}`}
            </div>
          ) : null}
        </div>
      </AbsoluteFill>
    </Backdrop>
  );
};

// ── 5. Theory verdict: a theory tested against the record ──────────────
const TheoryCard: React.FC<{g: CaseGraphicData; total: number; s: number}> = ({g, total, s}) => {
  const {frame, enter, out} = useEnvelope(total);
  const broken = g.verdict === 'टूटी';
  const strike = interpolate(frame, [40, 52], [0, 1],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Backdrop opacity={out * Math.min(enter * 1.4, 1)}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center',
        paddingBottom: 160 * s}}>
        <div style={{minWidth: 860 * s, maxWidth: 1300 * s, transform: `scale(${interpolate(enter, [0, 1], [0.94, 1])})`,
          backgroundColor: 'rgba(10,14,22,0.82)', border: `${2 * s}px solid rgba(255,255,255,0.14)`,
          padding: `${46 * s}px ${60 * s}px`, boxShadow: '0 30px 80px rgba(0,0,0,0.6)'}}>
          <div style={{fontFamily: mono(), fontWeight: 700, fontSize: 28 * s, color: AMBER,
            letterSpacing: 4 * s}}>THEORY</div>
          <div style={{position: 'relative', display: 'inline-block', marginTop: 10 * s}}>
            <div style={{fontFamily: sans(), fontWeight: 800, fontSize: 70 * s, color: 'white',
              lineHeight: 1.28}}>{g.title}</div>
            {broken ? (
              <div style={{position: 'absolute', left: -6 * s, top: '52%', height: 8 * s,
                width: `calc(${strike * 100}% + ${12 * s}px)`, backgroundColor: RED,
                transform: 'rotate(-2deg)'}} />
            ) : null}
          </div>
          {(g.lines || [])[0] ? (
            <div style={{marginTop: 22 * s, fontFamily: sans(), fontSize: 40 * s,
              color: 'rgba(255,255,255,0.88)', lineHeight: 1.42}}>
              <Words text={(g.lines || [])[0]} startFrame={14} />
            </div>
          ) : null}
          <div style={{display: 'flex', justifyContent: 'flex-end', marginTop: 18 * s}}>
            <div style={{backgroundColor: 'rgba(238,231,215,0.92)', padding: `${8 * s}px ${14 * s}px`}}>
              <Stamp text={g.verdict || ''} at={44} size={46 * s} rotate={-6} />
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </Backdrop>
  );
};

export const CaseGraphic: React.FC<{g: CaseGraphicData; totalFrames: number}> = ({
  g, totalFrames}) => {
  const {width, height} = useVideoConfig();
  const s = Math.min(width / 1920, height / 1080);
  switch (g?.type) {
    case 'document': return <DocumentCard g={g} total={totalFrames} s={s} />;
    case 'timeline': return <Timeline g={g} total={totalFrames} s={s} />;
    case 'clue': return <ClueTag g={g} total={totalFrames} s={s} />;
    case 'quote': return <QuoteCard g={g} total={totalFrames} s={s} />;
    case 'theory': return <TheoryCard g={g} total={totalFrames} s={s} />;
    default: return null;
  }
};
