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
  return <span className="badge his" title="Levels he stated in the transcripts">his level{stated.length > 1 ? 's' : ''}: {stated.map((t) => t.value).join(' / ')}</span>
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
          <p><b>What it measures.</b> {explain.measures}</p>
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
                    ? <><b>{t.op ? t.op + ' ' : ''}{t.value}{t.unit ? ' ' + t.unit : ''}</b> - {t.name}{t.as_of ? <span className="muted"> (said {t.as_of})</span> : null}{t.direction ? <span className="muted"> · {t.direction}</span> : null}</>
                    : <><span className="badge muted">threshold TBD</span> {t.name}{t.note ? <span className="muted"> · {t.note}</span> : null}</>}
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
                      {c.url ? <a href={c.url} target="_blank" rel="noreferrer">{c.date} @ {c.at}</a> : <span>{c.date} @ {c.at} <span className="muted">(no video link)</span></span>}
                    </span>{' '}
                    "{c.en}" <span className="muted">· {c.file}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
          {explain.open_questions && explain.open_questions.length > 0 && (
            <div className="small muted">Open question{explain.open_questions.length > 1 ? 's' : ''} for Jenny: {explain.open_questions.join(', ')} (see the "Open questions" tab)</div>
          )}
        </div>
      )}
    </div>
  )
}
