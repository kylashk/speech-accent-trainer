import react from '@vitejs/plugin-react';
import {defineConfig} from 'vite';
import RubyPlugin from 'vite-plugin-ruby';

export default defineConfig({
  plugins: [RubyPlugin(), react()],
  // Keep in step with allow_browser in app/controllers/application_controller.rb.
  build: {target: ['safari16', 'ios16', 'chrome107', 'edge107', 'firefox104']},
});
