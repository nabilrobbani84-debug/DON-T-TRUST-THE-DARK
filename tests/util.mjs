import fs from 'node:fs'; import { World, Game, SECTORS } from '../web/js/sim.js';
export const H = Object.fromEntries(SECTORS.map(n => [n, JSON.parse(fs.readFileSync(new URL(`../web/assets/geo/${n}.json`, import.meta.url)))]));
export const team = (humans = 1) => ['adam', 'maya', 'elias', 'sarah'].map((c, i) => ({ id: 'p' + i, ch: c, name: c, bot: i >= humans })); let W0; export const make = (seed, o = {}) => new Game(o.fresh ? new World(H) : W0 ||= new World(H), { seed, players: team(o.humans), ...o }); export const START = { x: 2.2, y: 3.6 };
