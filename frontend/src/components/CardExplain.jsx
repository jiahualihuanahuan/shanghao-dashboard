import React, { useState } from 'react'

/**
 * Plain-English explanation block for one dashboard card. All content comes from config/cards.yaml via
 * /api/panels (chart.explain) - nothing about any indicator is hardcoded here.
 *
 * Honesty rules rendered by this component:
 *  - coverage "not_covered" shows "not discussed in the transcripts" instead of a view;
 *  - a threshold with value null is shown as "threshold TBD" (never a guessed number);
 *  - every cited statement links to the episode (when the YouTube id is known) and names the Drive transcript file.
 */
const COVER = {
  covered: { label: 'covered in transcripts', cls: 'ok' },
  partial: { label: 'partly covered', cls: 'warn' },
  not_covered: { label: 'not discussed', cls: 'muted' },
}

export function ThresholdBadge({ explain }) {
  if (!explain) return null
  const stated = (explain.thresholds || []).filter((t) => t.status === 'stated')
  if (!stated.length) return <span className="badge muted" title="No usable numeric level in the transcripts">threshold TBD</span>
  const his = stated.filter((t) => !t.not_his)
  if (!his.length) return <span className="badge muted" title="Reference level from another source (not his)">reference: {stated.map((t) => t.value).join(' / ')}</span>
  return <span className="badge his" title="Levels he stated in the transcripts">his level{his.length > 1 ? 's' : ''}: {his.map((t) => t.value).join(' / ')}</span>
}

/** Percentile bands computed from the history in the database (never typed in); the span is always stated. */
function Bands({ b }) {
  const names = Object.entries(b.levels)
  return (
    <p className="small">
      <b>Percentile bands</b> over {b.years} year{b.years === 1 ? '' : 's'} of data ({b.start} to {b.end}, {b.n} observations):{' '}
      {names.map(([k, v]) => k.slice(1) + 'th = ' + Number(v).toFixed(2)).join(' · ')}.
      {' '}Latest {Number(b.latest).toFixed(2)} sits at the <b>{b.latest_pctile}th percentile</b>.
    </p>
  )
}

export default function CardExplain({ explain, openAll }) {
  const [open, setOpen] = useState(false)
  if (!explain) return null
  const show = open || openAll
  const cov = COVER[explain.coverage] || COVER.partial
  return (
    <div className="explain">
      <div className="explain-bar">
        <span className={'badge ' + cov.cls}>{cov.label}</span>
        <ThresholdBadge explain={explain} />
        <button className="link" onClick={() => setOpen((v) => !v)} aria-expanded={!!show}>
          {show ? 'Hide' : 'What this means'}
        </button>
      </div>
      {show && (
        <div className="explain-body">
          {explain.attribution && <p className="note"><b>Source note.</b> {explain.attribution}</p>}
          <p><b>What it measures.</b> {explain.measures}</p>
          {explain.bands_data && <Bands b={explain.bands_data} />}
          <p><b>How to read it.</b> {explain.how_to_read}</p>
          <p className={explain.coverage === 'not_covered' ? 'muted' : ''}>
            <b>Shanghao's view.</b> {explain.his_view}
          </p>
          {explain.direction && <p><b>Bullish / bearish.</b> {explain.direction}</p>}
          <div className="small">
            <b>Thresholds.</b>
            <ul className="thr">
              {(explain.thresholds || []).map((t, i) => (
                <li key={i}>
                  {t.status === 'stated'
                    ? <><b>{t.op ? t.op + ' ' : ''}{t.value}{t.unit ? ' ' + t.unit : ''}</b> - {t.name}{t.as_of ? <span className="muted"> ({t.not_his ? 'not his; as of' : 'said'} {t.as_of})</span> : null}{t.direction ? <span className="muted"> · {t.direction}</span> : null}</>
                    : <><span className="badge muted">threshold TBD</span> {t.name}{t.note ? <span className="muted"> · {t.note}</span> : null}</>}
                  {t.status === 'stated' && t.note ? <span className="muted"> · {t.note}</span> : null}
                </li>
              ))}
            </ul>
          </div>
          {explain.citations && explain.citations.length > 0 && (
            <div className="small">
              <b>Where he said it</b> <span className="muted">(auto-transcribed; times are approximate)</span>
              <ul className="cites">
                {explain.citations.map((c, i) => (
                  <li key={i}>
                    <span className="nowrap">
                      {c.other_creator ? <span>{c.file} @ {c.at}{c.date ? ' (' + c.date + ')' : ''}</span> : c.external ? <a href={c.url} target="_blank" rel="noreferrer">{c.file}{c.date ? ' (' + c.date + ')' : ''}</a> : c.url ? <a href={c.url} target="_blank" rel="noreferrer">{c.date} @ {c.at}</a> : <span>{c.date} @ {c.at} <span className="muted">(no video link)</span></span>}
                    </span>{' '}
                    "{c.en}" {c.other_creator ? <span className="badge warn" title={c.creator ? c.creator + ' channel; not Shanghao' : "Unnamed second channel in Drive folder 2; not Shanghao"}>{c.creator ? c.creator + ' · not Shanghao' : 'other creator, not Shanghao'}</span> : c.external ? <span className="badge warn">not a transcript</span> : <span className="muted">· {c.file}</span>}
                  </li>
                ))}
              </ul>
            </div>
          )}
          {explain.resolved_questions && explain.resolved_questions.length > 0 && (
            <div className="small muted">Resolved question{explain.resolved_questions.length > 1 ? 's' : ''}: {explain.resolved_questions.join(', ')} (answers in the "Open questions" tab)</div>
          )}
          {explain.open_questions && explain.open_questions.length > 0 && (
            <div className="small muted">Open question{explain.open_questions.length > 1 ? 's' : ''} for Jenny: {explain.open_questions.join(', ')} (see the "Open questions" tab)</div>
          )}
        </div>
      )}
    </div>
  )
}
