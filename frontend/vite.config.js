import { defineConfig } from 'vite';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
const here=fileURLToPath(new URL('.',import.meta.url));
export default defineConfig({build:{outDir:resolve(here,'../static/dist'),emptyOutDir:true,rollupOptions:{output:{inlineDynamicImports:true}},lib:{entry:resolve(here,'src/main.js'),name:'WorldLinkFrontend',formats:['iife'],fileName:()=> 'worldlink.bundle.js'}}});
