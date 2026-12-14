import '@fontsource/andika/400.css';
import '@fontsource/andika/700.css';
import '@fontsource/noto-sans/greek-400.css';
import '@fontsource/noto-sans/greek-700.css';
import '../styles.css';

import {StrictMode} from 'react';
import {createRoot} from 'react-dom/client';

import {App} from '../app';

const root = document.getElementById('root');
if (!root) throw new Error('Missing #root');
createRoot(root).render(<StrictMode><App /></StrictMode>);
