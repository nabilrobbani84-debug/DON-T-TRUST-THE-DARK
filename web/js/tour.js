// Viewpoints of the location tour. Also used by the picture tests, so both always look at the same places. [x, y, yaw, pitch] in metres; yaw 0 looks north, +pi/2 west.
const W = Math.PI / 2;
export const VIEWS = {
  entrance: [108.4, 9.2, W, .05], exterior: [72, 13.4, W + .12, .16], industrial: [66, -16.6, W + .75, .14], helipad: [61.6, 39.6, .10, .02], cave: [40.5, -29.6, W - .1, 0],
  lobby: [35.2, 9.6, W, .08], medical: [-9.8, -2, Math.PI, -.03], archive: [3.9, -11.2, Math.PI * .60, -.08], pipes: [7.2, -1.4, Math.PI * 1.13, -.02], flooded: [10, -15.6, Math.PI, -.05], containment: [15.6, -41.6, -W, .06], core: [11.4, -33.6, Math.PI * .76, .1], station: [-6.4, 3.5, .1, -.02]
};
export const TOUR = Object.keys(VIEWS), MOODN = ['normal', 'emergency', 'failure', 'danger', 'psych', 'final'];
