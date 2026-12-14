import {Practice} from './practice';
import {Progress} from './progress';

export function App() {
  const onProgress = window.location.pathname === '/progress';
  return (
    <>
      <header className="site">
        <nav>
          <a href="/" aria-current={onProgress ? undefined : 'page'}>Practice</a>
          <a href="/progress" aria-current={onProgress ? 'page' : undefined}>Progress</a>
        </nav>
        <p className="muted">
          About: highlights come from a speech model with about 50% precision, so they are suggestions. You decide.
        </p>
      </header>
      <main>{onProgress ? <Progress /> : <Practice />}</main>
    </>
  );
}
