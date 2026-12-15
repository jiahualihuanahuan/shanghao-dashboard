import React, { useEffect, useState } from 'react'
import { api } from '../api'

/** "Open questions" tab: unclear thresholds/rules, proposed-but-not-built indicators, and per-card transcript coverage.
 *  Data: /api/cards (config/cards.yaml). */
export default function OpenQuestions() {
  const [d, setD] = useState(null)
  const [err, setErr] = useState(null)
  useEffect(() => { api('/cards').then(setD).catch((e) => setErr(String(e))) }, [])
  if (err) return <div className="empty">{err}</div>
  if (!d) return <div className="empty muted">loading...</div>
  const cards = Object.entries(d.cards)
  const qs = Object.values(d.open_questions)
  const openQs = qs.filter((q) => q.status !== 'resolved')
  const resolved = qs.filter((q) => q.status === 'resolved')
  const by = (k) => cards.filter(([, c]) => c.coverage === k).map(([id]) => id)
  return (
    <div>
      <h3>Open questions for Jenny ({openQs.length} still open, {resolved.length} resolved)</h3>
      <p className="small muted">Thresholds or rules that the transcripts leave unclear are <b>not guessed</b>: the card shows "threshold TBD" until answered.
        Each question shows its answer once resolved; edit them in <code>config/cards.yaml</code>.</p>
      <ol className="oq">
        {Object.entries(d.open_questions).map(([k, v]) => (
          <li key={k} value={Number(k.slice(1))} className={v.status === 'resolved' ? 'resolved' : ''}>
            <b>{k}.</b> {v.question} <span className={'tag ' + (v.status === 'resolved' ? 'res' : 'open')}>{v.status}</span>
            {v.answer && <div className="small muted">{v.status === 'resolved' ? 'Answer: ' : 'Status: '}{v.answer}</div>}
          </li>
        ))}
      </ol>
      <h3>Proposed indicators (not built)</h3>
      <p className="small muted">He stresses these, but there is no free source or they are not stressed enough.</p>
      <table>
        <thead><tr><th>Indicator</th><th>Why not built</th><th>Evidence</th></tr></thead>
        <tbody>{d.proposals.map((p, i) => <tr key={i}><td>{p.name}</td><td>{p.why}</td><td className="muted">{p.evidence}</td></tr>)}</tbody>
      </table>
      <h3>Transcript coverage per card</h3>
      <div className="small">
        <p><b>Covered ({by('covered').length}):</b> {by('covered').join(', ')}</p>
        <p><b>Partly covered ({by('partial').length}):</b> {by('partial').join(', ')}</p>
        <p><b>Not discussed ({by('not_covered').length}):</b> {by('not_covered').join(', ')}</p>
      </div>
      <p className="small muted">Source: {d.transcripts} (as of {d.as_of}).</p>
    </div>
  )
}
