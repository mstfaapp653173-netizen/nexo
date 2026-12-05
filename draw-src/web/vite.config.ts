import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { fileURLToPath } from 'node:url'

export default defineConfig(({ mode }) => ({
  plugins: [react()],
  base: './',
  build: { outDir: mode === 'e2e' ? 'dist-e2e' : 'dist', sourcemap: false },
  // e2e builds swap the Supabase client for a local test relay
  resolve: mode === 'e2e'
    ? { alias: [{ find: /^\.{1,2}\/(lib\/)?supabase$/, replacement: fileURLToPath(new URL('../e2e/supabase-shim.ts', import.meta.url)) }] }
    : {},
}))
