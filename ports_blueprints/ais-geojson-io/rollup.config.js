import resolve from '@rollup/plugin-node-resolve';
import commonjs from '@rollup/plugin-commonjs';
import css from 'rollup-plugin-css-only';
import json from '@rollup/plugin-json';
import copy from 'rollup-plugin-copy';

export default {
  input: 'src/main.js',
  output: {
    file: 'dist/bundle.js',
    format: 'iife',
    name: 'app',
    sourcemap: true,
    globals: {
      'leaflet': 'L'
    }
  },
  plugins: [
    resolve({
      browser: true,
      preferBuiltins: false
    }),
    commonjs(),
    json(),
    css({ output: 'bundle.css' }),
    copy({
      targets: [
        { src: 'src/index.html', dest: 'dist' },
        { src: 'src/icons', dest: 'dist' }
      ]
    })
  ]
};
