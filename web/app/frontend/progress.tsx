import {useEffect, useState} from 'react';

import {getProgress, ProgressRow} from './api';
import {dueIn, exampleText, ipaFor} from './coach';

export function Progress() {
  const [rows, setRows] = useState<ProgressRow[] | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    getProgress()
      .then((progress) => setRows(progress.contrasts))
      .catch((e: unknown) => {
        console.error(e);
        setError('Couldn’t load your progress. Reload the page to try again.');
      });
  }, []);

  if (error) return <p className="error" role="alert">{error}</p>;
  if (!rows) return <p className="muted">Loading…</p>;

  const now = new Date();
  return (
    <article className="progress">
      <h1>Progress</h1>
      <p>
        Each meter is the chance you would get that contrast right a week from now, estimated from your own grades.
        The tick marks 90%, the level the scheduler aims to keep you at.
      </p>
      <ul>
        {rows.map((row) => (
          <li key={row.key}>
            <span className="ipa">{ipaFor(row.key)}</span>
            <p className="contrast-name">
              <strong>{row.name}</strong>
              <span>As in {exampleText(row.example)}</span>
            </p>
            <div className="strength">
              <div className="meter" aria-hidden="true"><div style={{width: `${row.strength}%`}} /></div>
              <p>{row.state === 'new' ? 'New, not practiced yet' : `${row.strength}% in a week`}</p>
              <p className="muted">
                Due {dueIn(row.due, now)}
                {row.reps > 0 && `, ${row.reps} review${row.reps === 1 ? '' : 's'}`}
              </p>
            </div>
          </li>
        ))}
      </ul>
    </article>
  );
}
