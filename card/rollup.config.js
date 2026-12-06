import resolve from '@rollup/plugin-node-resolve';
import terser from '@rollup/plugin-terser';
import typescript from '@rollup/plugin-typescript';

// The built card is committed inside the integration, which serves it to the
// Home Assistant frontend; users install a single thing.
export default {
  input: 'src/thermostats-timers-card.ts',
  output: {
    file: '../custom_components/thermostats_timers/frontend/thermostats-timers-card.js',
    format: 'es',
  },
  plugins: [
    resolve(),
    typescript({ noEmit: false, allowImportingTsExtensions: false, include: ['src/**/*'] }),
    terser({ format: { comments: false } }),
  ],
};
