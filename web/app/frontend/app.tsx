import {Practice} from './practice';
import {Progress} from './progress';

export function App() {
  const onProgress = window.location.pathname === '/progress';
  return (
    <>
      <div className="panel">
        <header className="site">
          <span className="brand">Accent Coach</span>
          <nav>
            <a href="/" aria-current={onProgress ? undefined : 'page'}>Practice</a>
            <a href="/progress" aria-current={onProgress ? 'page' : undefined}>Progress</a>
          </nav>
        </header>
        <main>{onProgress ? <Progress /> : <Practice />}</main>
      </div>
      <footer className="site">
        Marks come from a speech model that is right about half the time. They are suggestions; you grade yourself.
      </footer>
    </>
  );
}
