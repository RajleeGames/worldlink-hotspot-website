// Optional Vite bundle: load the same server-rendered reactive islands with npm Vue.
import * as Vue from 'vue';
window.Vue=Vue;
import('../../static/js/app.js').catch(console.error);
