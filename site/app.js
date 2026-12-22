import * as THREE from 'three';
import { OrbitControls } from './vendor/OrbitControls.js';
import { GLTFLoader } from './vendor/GLTFLoader.js';

const $ = (id) => document.getElementById(id);

// =====================================================================
// Data
// =====================================================================
const PARTS = [
  { title: 'Electronics', rows: [
    ['UltiMachine Mini-Rambo 1.3a', 1, 'Controller: ATmega2560 with four A4982 drivers on board', 'mini_rambo', 'on hand'],
    ['USB-C PD trigger module, set to 20 V', 1, 'Turns a USB-C charger into the board supply. Clips under the cover', 'pd_trigger'],
    ['USB-C PD charger, 60 W or more', 1, 'Power'],
    ['USB-C cable, 10 ft', 1, 'Power, up to the bot'],
    ['1.3 inch I2C OLED module, SH1106, 4 pins', 1, 'Shows the file list and what is being drawn', 'oled'],
    ['EC11 rotary encoder with push switch, 20 mm D shaft, nut', 1, 'The wheel: turn to scroll, press to choose', 'encoder'],
    ['microSD breakout, 5 V type with level shifting', 1, 'Reads the drawings', 'sd_module'],
    ['microSD card', 1, 'Holds the drawings as G-code files'],
    ['ESP32-WROOM dev board (Inland ESP32-WROOM-32D or similar)', 1, 'Wi-Fi: runs ESP3D and serves the web page', 'esp32'],
    ['Logic level shifter, 5 V to 3.3 V', 1, 'On the one wire that runs from the Mini-Rambo into the ESP32'],
    ['5-way lever connector', 2, 'Shares the board\'s 5 V and ground between the screen, card reader, servo and Wi-Fi board'],
    ['USB-B cable', 1, 'Set-up and firmware only. Not needed once drawings are on the card'],
    ['18 AWG wire, red and black', '30 cm', 'PD trigger to PWR IN', 'wire_power'],
    ['Dupont jumper, 20 cm', 20, 'Screen, wheel, card reader, servo and Wi-Fi board to the P1, P2 and P3 headers', 'wire_servo,wire_oled,wire_wheel,wire_sd,wire_esp'],
  ]},
  { title: 'Motion', rows: [
    ['NEMA 17 pancake stepper, 1 A, 17 Ncm', 2, 'One per belt, hung under the deck', 'stepper_left,stepper_right'],
    ['Stepper cable to 4-pin 2.54 mm plug, 20 cm', 2, 'Motor to the X and Y sockets', 'wire_left,wire_right'],
    ['GT2 pulley, 16 tooth, 5 mm bore', 2, 'Belt drive', 'pulley_left,pulley_right'],
    ['623ZZ bearing', 2, 'Idler that keeps the belt wrapped on the pulley', 'idler_left,idler_right'],
    ['GT2 belt, 6 mm wide', '10 m', 'Two runs, pin to bot, with a hanging tail each'],
    ['Thumbtacks or small screws', 2, 'Wall pins for the belt ends'],
  ]},
  { title: 'Pen', rows: [
    ['MG90S metal-gear micro servo', 1, 'Pen lift', 'servo_mg90s'],
    ['Crayola Ultra-Clean washable markers', '1 pack', 'The pen', 'marker'],
    ['M3 thumb screw', 1, 'Clamps the marker in the sleeve', 'thumbscrew'],
  ]},
  { title: 'Fasteners', rows: [
    ['M3 × 45 socket head', 4, 'One per corner, from the face: cover, deck, then into the foot', 'foot_bolts'],
    ['M3 × 6', 12, 'Motors to the deck (8), board to its standoffs (4)', 'motor_screws_left,motor_screws_right,board_screws'],
    ['M3 × 10', 2, 'Idler bearings', 'idler_bolts'],
    ['M3 × 8', 1, 'The pin between the lift arm and the pen sleeve', 'pin_screw'],
    ['M3 heat-set insert, 4 long × 5 OD', 11, 'Standoffs (4), feet (4), idlers (2), sleeve (1)', 'inserts_chassis,inserts_feet,insert_sleeve'],
    ['Servo mounting screws', 2, 'Come with the servo', 'servo_screws'],
    ['Felt dots, 10 mm', 4, 'Under the feet, so they slide on paint'],
  ]},
  { title: 'Printed', note: 'Six designs, nine pieces', rows: [
    ['Chassis', 1, 'Deck with the pen tower, board standoffs, idler bosses and servo cradle', 'chassis'],
    ['Cover, two colours', 1, 'Grey shell with the screen window, and lettering and rings inlaid in the pen-sleeve colour. The ChiLab+Burtonwood signature is sunk into the side', 'cover'],
    ['Pen sleeve', 1, 'Holds the marker, slides in the tower', 'pen_sleeve'],
    ['Lift arm', 1, 'Presses onto the servo and drives the sleeve', 'lift_arm'],
    ['Wheel', 1, 'Thumb wheel on the encoder, in the inlay colour', 'wheel'],
    ['Foot', 4, 'Stands the deck 24 mm off the wall and takes the corner bolt', 'foot_1,foot_2,foot_3,foot_4'],
  ]},
];

// Build steps. cam: [target in bot coordinates, camera offset in bench coordinates (x, up, toward you)].
const STEPS = [
  { title: 'Set the heat inserts', needs: 'Chassis, 4 feet, pen sleeve, 11 inserts, soldering iron',
    text: 'Press six inserts into the chassis: one in each board standoff and one in each idler boss. Then one into the top of each foot, and one into the boss on the pen sleeve.',
    cam: [[0, -50, 27], [130, 360, 330]] },
  { title: 'Hang the motors', needs: '2 motors, 8 × M3 × 6',
    text: 'Bring each motor up under the deck with its shaft through the large hole and its plug facing the board end. Four screws each, from the top.',
    cam: [[0, 0, 20], [170, 230, 300]] },
  { title: 'Pulleys and idlers', needs: '2 pulleys, 2 bearings, 2 × M3 × 10',
    text: 'Slide a pulley onto each shaft, hub down, and tighten its grub screws. Bolt a bearing onto each idler boss. The bearing should sit level with the toothed part of the pulley.',
    cam: [[0, -4, 34], [150, 250, 240]] },
  { title: 'Drop in the pen sleeve', needs: 'Pen sleeve',
    text: 'Lower the sleeve into the tower with its tab in the slot. It should slide freely and not turn.',
    cam: [[0, 8, 40], [-190, 230, 210]] },
  { title: 'Servo and lift arm', needs: 'Servo, lift arm, 2 servo screws, 1 × M3 × 8',
    text: 'Press the lift arm onto the servo first, pointing at the pen. Lower the servo into its cradle, screw both ears to the posts, then pass the M3 × 8 through the fork in the sleeve tab into the arm. That screw is the pin that lifts the pen.',
    cam: [[2, 26, 36], [-200, 200, 150]] },
  { title: 'Mount the board', needs: 'Mini-Rambo, 4 × M3 × 6',
    text: 'USB socket toward the bottom edge, components facing up. Four screws into the standoffs.',
    cam: [[0, -85, 34], [120, 330, 290]] },
  { title: 'Plug in the motors and servo', needs: '2 stepper cables, 3 jumpers, 2 lever connectors',
    text: 'Feed each motor lead up through its slot in the deck. Left motor to the X socket, right motor to Y. Servo signal to P1 pin 3. Run one jumper from P1 pin 10 (5 V) and one from P1 pin 9 (ground) into the two lever connectors, and plug the red and brown servo wires into them. The wiring page has every pin.',
    cam: [[0, -70, 36], [60, 400, 230]] },
  { title: 'Fit out the cover', needs: 'PD trigger, 18 AWG wire, screen, encoder and nut, card reader, Wi-Fi board, level shifter, 17 jumpers',
    text: 'Turn the cover over. Slide the power trigger (set to 20 V, wires soldered on), the card reader and the screen along their rails, and the Wi-Fi board into its corner clips with the antenna end away from the pen. Push the encoder through its hole from inside and tighten its nut on the face. Put jumpers on all four before the cover goes on, with the level shifter in the receive wire of the Wi-Fi board.',
    cam: [[170, -45, 25], [30, 380, 230]] },
  { title: 'Cover and feet', needs: '4 feet, 4 × M3 × 45',
    text: 'Screw the power wires into the PWR IN plug, minus and plus as printed on the board, and push the plug home. Plug the screen, wheel, card reader and Wi-Fi jumpers onto P1, P2 and P3. Lower the cover and hold a foot under each corner. One bolt goes down through the face at each corner, through the deck, into the foot.',
    cam: [[0, -45, 30], [220, 250, 380]] },
  { title: 'Marker and wheel', needs: 'Marker, M3 thumb screw, wheel',
    text: 'Slide the marker in until its tip is level with the feet, then nip up the thumb screw. Push the wheel onto the encoder shaft.',
    cam: [[0, -20, 70], [240, 200, 330]] },
  { title: 'Hang it on the wall', needs: '2 wall pins, belt',
    text: 'Pin one end of each belt to the wall. Run the belt over the top of its pulley, down the inside and out under the idler, and let the tail hang. The bot rests on its feet and the pen. Put the card in, turn the wheel to a drawing and press, or open its page on your phone.',
    wall: true },
];

// when each object appears: name -> [{s: step, from, to, d: delay, draw}]
const Z = (z) => [0, 0, z];
const STAGES = {
  chassis: [{ s: 0, from: Z(0) }],
  inserts_chassis: [{ s: 0, from: Z(60), d: .4 }],
  stepper_left: [{ s: 1, from: Z(-75) }], stepper_right: [{ s: 1, from: Z(-75), d: .25 }],
  motor_screws_left: [{ s: 1, from: Z(60), d: 1.1 }], motor_screws_right: [{ s: 1, from: Z(60), d: 1.35 }],
  pulley_left: [{ s: 2, from: Z(60) }], pulley_right: [{ s: 2, from: Z(60), d: .2 }],
  idler_left: [{ s: 2, from: Z(70), d: .9 }], idler_right: [{ s: 2, from: Z(70), d: 1.1 }],
  idler_bolts: [{ s: 2, from: Z(90), d: 1.7 }],
  pen_sleeve: [{ s: 3, from: Z(110) }],
  insert_sleeve: [{ s: 3, from: Z(0) }],
  servo_mg90s: [{ s: 4, from: Z(80) }], lift_arm: [{ s: 4, from: Z(80) }],
  servo_screws: [{ s: 4, from: [-45, 0, 0], d: 1.2 }],
  pin_screw: [{ s: 4, from: [-50, 0, 0], d: 2.0 }],
  mini_rambo: [{ s: 5, from: Z(90) }],
  board_screws: [{ s: 5, from: Z(70), d: 1.1 }],
  wire_left: [{ s: 6, draw: true }], wire_right: [{ s: 6, draw: true, d: .8 }], wire_servo: [{ s: 6, draw: true, d: 1.6 }],
  // step 8 shows the cover turned over on the bench (see coverGroup), so these slide in its own frame, where -z is up
  cover: [{ s: 7, from: Z(0) }],
  pd_trigger: [{ s: 7, from: [0, 45, -30], d: .5 }],
  oled: [{ s: 7, from: [0, -45, -30], d: 1.5 }],
  sd_module: [{ s: 7, from: [0, 45, -30], d: 1.0 }],
  encoder: [{ s: 7, from: Z(-70), d: 2.0 }],
  esp32: [{ s: 7, from: [0, -45, -30], d: 2.5 }],
  wire_power: [{ s: 8, draw: true, d: 2.0 }], wire_oled: [{ s: 8, draw: true, d: 2.2 }], wire_wheel: [{ s: 8, draw: true, d: 2.4 }], wire_sd: [{ s: 8, draw: true, d: 2.6 }], wire_esp: [{ s: 8, draw: true, d: 2.8 }],
  wheel: [{ s: 9, from: Z(60), d: 2.0 }],
  foot_1: [{ s: 8, from: Z(-80), d: 3.6 }], foot_2: [{ s: 8, from: Z(-80), d: 3.6 }],
  foot_3: [{ s: 8, from: Z(-80), d: 3.6 }], foot_4: [{ s: 8, from: Z(-80), d: 3.6 }],
  inserts_feet: [{ s: 8, from: Z(-80), d: 3.6 }],
  foot_bolts: [{ s: 8, from: Z(70), d: 4.4 }],
  marker: [{ s: 9, from: Z(170) }],
  thumbscrew: [{ s: 9, from: [45, 0, 0], d: 1.2 }],
};

const EXPLODE = { cover: 110, pd_trigger: 110, oled: 110, sd_module: 110, encoder: 110, esp32: 110, wheel: 140, marker: 200, pen_sleeve: 75, lift_arm: 42, servo_mg90s: 42, mini_rambo: 48,
  pulley_left: 16, pulley_right: 16, idler_left: 30, idler_right: 30, stepper_left: -38, stepper_right: -38,
  foot_1: -70, foot_2: -70, foot_3: -70, foot_4: -70 };
const CAD_PARTS = new Set(['chassis', ...Object.keys(EXPLODE)]);
const WITH_COVER = new Set(['cover', 'pd_trigger', 'wire_power', 'oled', 'sd_module', 'encoder', 'wheel', 'esp32', 'wire_oled', 'wire_wheel', 'wire_sd', 'wire_esp']);

const boardXY = (xb, yb) => [-(yb - 60.5), (xb - 25) - 138];

// =====================================================================
// Parts list
// =====================================================================
const partsEl = $('parts');
for (const g of PARTS) {
  const d = document.createElement('div');
  d.className = 'group';
  d.innerHTML = `<div class="gh"><h3>${g.title}</h3><span>${g.note || ''}</span></div><table>` +
    g.rows.map(r => `<tr data-n="${r[3] || ''}"><td class="q">${r[1]}</td><td>${r[0]}${r[4] ? `<span class="tag">${r[4]}</span>` : ''}</td><td class="w">${r[2]}</td></tr>`).join('') +
    '</table>';
  partsEl.appendChild(d);
}

// =====================================================================
// Files
// =====================================================================
$('filesTable').innerHTML = '<tr><th>Part</th><th>Pieces</th><th>For the slicer</th><th>For CAD</th></tr>' +
  [['Chassis', 1, 'chassis'], ['Pen sleeve', 1, 'pen_sleeve'], ['Lift arm', 1, 'lift_arm'], ['Wheel', 1, 'wheel'], ['Foot', 4, 'foot']]
    .map(([n, q, f]) => `<tr><td>${n}</td><td>${q}</td><td><a href="../print/${f}.stl" download>${f}.stl</a></td><td><a href="../print/${f}.step" download>${f}.step</a></td></tr>`).join('') +
  '<tr><td>Cover, both colours, face down</td><td>1</td><td><a href="../print/cover_two_colour.3mf" download>cover_two_colour.3mf</a></td><td><a href="../print/cover.step" download>cover.step</a></td></tr>' +
  '<tr><td>Cover, colours as separate files</td><td></td><td><a href="../print/cover_body.stl" download>cover_body.stl</a> &nbsp; <a href="../print/cover_inlay.stl" download>cover_inlay.stl</a></td><td></td></tr>' +
  '<tr><td>Whole bot</td><td></td><td></td><td><a href="../print/bot_assembly.step" download>bot_assembly.step</a></td></tr>';

// =====================================================================
// Wiring diagram
// =====================================================================
(function wiring() {
  const S = 4, bx = 380, by = 96;
  const sv = (x, y) => [bx + (x + 35.5) * S, by + (-33 - y) * S];
  const C = { left: '#2f63c9', right: '#1f8a5b', sig: '#d9821a', red: '#cf3a2c', blk: '#1d1f23', usb: '#6b7079', scr: '#7a4fc0', whl: '#c2357f', sd: '#0e8f8f', wifi: '#8a6d1f' };
  // [label, gerber x, gerber y, size along gerber x, size along gerber y, used]
  const conns = [
    ['X MOTOR', 41, 29, 12.5, 6, 1], ['Y MOTOR', 54, 29, 12.5, 6, 1], ['', 67, 29, 12.5, 6], ['', 67, 36, 12.5, 6], ['', 80, 29, 12.5, 6],
    ['PWR IN', 106.2, 38.4, 21, 12, 1], ['', 125, 76.2, 9, 21], ['P1', 75, 91.3, 12.7, 5, 1], ['P2', 74.9, 82, 12.7, 5, 1], ['P3', 87.5, 89, 5, 12.7, 1],
    ['USB-B', 33, 64, 16, 12, 1], ['', 39, 85, 9.5, 6], ['', 49.5, 85, 9.5, 6], ['', 60, 85, 9.5, 6], ['', 39, 91, 9.5, 6], ['', 49.5, 91, 9.5, 6], ['', 60, 91, 9.5, 6],
    ['', 85.1, 54.6, 6, 7], ['', 85.1, 62.5, 6, 7], ['', 85.1, 70.4, 6, 7], ['', 95.4, 65.1, 7, 6], ['', 87.7, 78.4, 6, 7],
    ['', 91.3, 36.4, 5, 17], ['', 111.1, 53.8, 5, 17], ['', 118.5, 53.9, 5, 17], ['', 66.5, 64, 14, 14],
  ];
  const pos = {};
  let s = `<svg viewBox="0 0 1020 640" xmlns="http://www.w3.org/2000/svg" font-family="Helvetica Neue,Helvetica,Arial,sans-serif" font-size="14">`;
  s += `<rect x="${bx}" y="${by}" width="${71 * S}" height="${105 * S}" rx="6" fill="#e3ede4" stroke="#2c6b45" stroke-width="1.5"/>`;
  s += `<text x="${bx}" y="${by - 10}" fill="#2c6b45" font-size="13">Mini-Rambo 1.3a</text>`;
  for (const [label, xb, yb, sxb, syb, used] of conns) {
    const [cx, cy] = sv(...boardXY(xb, yb)), w = syb * S, h = sxb * S;
    if (label) pos[label] = { cx, cy, w, h };
    s += `<rect x="${cx - w / 2}" y="${cy - h / 2}" width="${w}" height="${h}" rx="2" fill="${used ? '#1d1f23' : '#c4cfc6'}"/>`;
  }
  const box = (x, y, w, h, t, sub) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="8" fill="#f6f5f1" stroke="#111214" stroke-width="1.2"/><text x="${x + w / 2}" y="${y + h / 2 + (sub ? -3 : 5)}" text-anchor="middle" font-weight="600">${t}</text>` + (sub ? `<text x="${x + w / 2}" y="${y + h / 2 + 15}" text-anchor="middle" fill="#5d626b" font-size="12.5">${sub}</text>` : '');
  const wire = (pts, c, w = 3) => `<polyline points="${pts.map(p => p.join(',')).join(' ')}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"/>`;
  const X = pos['X MOTOR'], Y = pos['Y MOTOR'], P = pos['PWR IN'], P1 = pos['P1'], P2 = pos['P2'], P3 = pos['P3'], U = pos['USB-B'];
  // left motor: down, under the board, up to the X socket
  s += wire([[230, 556], [730, 556], [730, X.cy], [X.cx + X.w / 2, X.cy]], C.left);
  s += wire([[800, Y.cy], [Y.cx + Y.w / 2, Y.cy]], C.right);
  s += wire([[598, 60], [598, P.cy - P.h / 2]], C.red) + wire([[622, 60], [622, P.cy - P.h / 2]], C.blk);
  const p3l = P3.cx - P3.w / 2, p2b = P2.cy + P2.h / 2;
  s += wire([[230, 121], [300, 121], [300, P3.cy - 5], [p3l, P3.cy - 5]], C.scr);
  s += wire([[230, 181], [280, 181], [280, P3.cy + 5], [p3l, P3.cy + 5]], C.wifi);
  s += wire([[230, 241], [256, 241], [256, P1.cy - 17], [P1.cx - P1.w / 2, P1.cy - 17]], C.sig);
  s += wire([[230, P1.cy - 6], [P1.cx - P1.w / 2, P1.cy - 6]], C.whl);
  s += wire([[230, P1.cy + 8], [266, P1.cy + 8], [266, p2b + 12], [P2.cx - 4, p2b + 12], [P2.cx - 4, p2b]], C.whl);
  s += wire([[230, 406], [P2.cx + 5, 406], [P2.cx + 5, p2b]], C.sd);
  s += wire([[U.cx, 516], [U.cx, 590]], '#fbfaf7', 9) + wire([[U.cx, 516], [U.cx, 590]], C.usb, 4);
  s += wire([[700, 36], [800, 36]], C.usb, 4);
  s += box(40, 516, 190, 80, 'Left motor', 'NEMA 17 pancake') + box(800, Y.cy - 40, 190, 80, 'Right motor', 'NEMA 17 pancake');
  s += box(40, 96, 190, 50, 'Screen', '1.3 inch OLED') + box(40, 156, 190, 50, 'Wi-Fi board', 'ESP32, through a level shifter') + box(40, 216, 190, 50, 'Pen servo', 'MG90S') + box(40, P1.cy - 30, 190, 60, 'Wheel', 'rotary encoder') + box(40, 376, 190, 60, 'Card reader', 'microSD') + box(520, 12, 180, 48, 'USB-C PD trigger', '20 V') + box(800, 12, 190, 48, 'USB-C charger', '60 W or more');
  s += box(U.cx - 95, 590, 190, 44, 'Laptop or Pi');
  const lab = (x, y, t, a = 'start', c = '#1d1f23') => `<text x="${x}" y="${y}" text-anchor="${a}" fill="${c}" font-size="13">${t}</text>`;
  s += lab(X.cx - X.w / 2 - 8, X.cy + 5, 'X MOTOR', 'end') + lab(Y.cx - Y.w / 2 - 8, Y.cy + 5, 'Y MOTOR', 'end');
  s += lab(P.cx - P.w / 2 - 8, P.cy + 5, 'PWR IN', 'end') + lab(U.cx + U.w / 2 + 8, U.cy + 5, 'USB-B');
  for (const [n, q] of [['P1', P1], ['P2', P2], ['P3', P3]]) s += `<text x="${q.cx}" y="${q.cy + 4}" text-anchor="middle" fill="#fff" font-size="11" font-weight="600">${n}</text>`;
  s += lab(240, 114, 'SDA, SCL', 'start', C.scr) + lab(240, 174, 'serial', 'start', C.wifi) + lab(240, P1.cy - 12, 'switch', 'start', C.whl) + lab(240, P1.cy + 24, 'A, B', 'start', C.whl) + lab(240, 399, 'SPI, 4 wires', 'start', C.sd);
  s += lab(40, 470, '5 V and ground for the screen, card reader, servo and Wi-Fi', 'start', '#5d626b') + lab(40, 488, 'come from P1 pins 10 and 9 through two lever connectors', 'start', '#5d626b');
  s += lab(635, 82, '+ and −, 18 AWG', 'start', '#5d626b') + lab(250, 548, 'left motor lead, to the socket on the far edge', 'start', '#5d626b');
  s += lab(750, 28, 'USB-C', 'middle', '#5d626b') + lab(U.cx + 12, 578, 'USB-B', 'start', '#5d626b');
  $('wiringSvg').innerHTML = s + '</svg>';

  const pin = (x, y, c = '#1d1f23') => `<rect x="${x - 9}" y="${y - 9}" width="18" height="18" rx="3" fill="${c}"/>`;
  const t = (x, y, v, c = '#1d1f23', sz = 12) => `<text x="${x}" y="${y}" text-anchor="middle" font-size="${sz}" fill="${c}" font-family="-apple-system,Helvetica,Arial,sans-serif">${v}</text>`;
  let m = `<svg viewBox="0 0 260 96">`;
  ['2B', '2A', '1A', '1B'].forEach((l, i) => { m += pin(58 + i * 48, 34, i < 2 ? C.left : C.right) + t(58 + i * 48, 62, l); });
  m += t(82, 84, 'coil 2', '#5d626b') + t(178, 84, 'coil 1', '#5d626b') + '</svg>';
  $('insMotor').innerHTML = m;
  const header = (id, colours) => {
    let p = `<svg viewBox="0 0 260 96">`;
    for (let i = 0; i < 5; i++) for (const [n, y, ty] of [[i * 2 + 1, 30, 12], [i * 2 + 2, 56, 82]])
      p += pin(46 + i * 42, y, colours[n] || '#b9b5ac') + t(46 + i * 42, ty, n, '#5d626b', 11);
    $(id).innerHTML = p + '</svg>';
  };
  header('insP1', { 2: C.whl, 3: C.sig, 9: '#7a4a22', 10: C.red });
  header('insP2', { 1: C.sd, 2: C.sd, 4: C.sd, 6: C.sd, 3: C.whl, 5: C.whl, 9: '#7a4a22' });
  header('insP3', { 3: C.wifi, 5: C.wifi, 6: C.scr, 8: C.scr });
  let w = `<svg viewBox="0 0 260 96">`;
  [['−', C.blk], ['+', C.red], ['−', '#b9b5ac'], ['+', '#b9b5ac']].forEach(([l, c], i) => { w += pin(58 + i * 48, 34, c) + t(58 + i * 48, 62, l, '#1d1f23', 15); });
  w += t(82, 84, 'PWR IN', '#5d626b') + t(178, 84, 'BED IN, empty', '#5d626b') + '</svg>';
  $('insPwr').innerHTML = w;
})();

// =====================================================================
// Scene
// =====================================================================
const canvas = $('c'), viewEl = $('view');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
const scene = new THREE.Scene();
scene.background = new THREE.Color('#e2e2de');
const camera = new THREE.PerspectiveCamera(32, 1, 10, 30000);
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
scene.add(new THREE.HemisphereLight(0xffffff, 0xa39c8f, 1.5));
const sun = new THREE.DirectionalLight(0xffffff, 2.2);
sun.position.set(700, 900, 1600);
scene.add(sun);

// wall, in mm. Origin is midway between the two pins.
const PIN = 750, AREA_W = 900, AREA_TOP = -375, AREA_H = 700;
const wallGroup = new THREE.Group();
scene.add(wallGroup);
const wall = new THREE.Mesh(new THREE.PlaneGeometry(9000, 9000), new THREE.MeshStandardMaterial({ color: '#e6e6e2', roughness: 1 }));
wall.position.set(0, -700, -1);
wallGroup.add(wall);
const bench = new THREE.Mesh(new THREE.PlaneGeometry(9000, 9000), new THREE.MeshStandardMaterial({ color: '#ebe8e1', roughness: 1 }));
bench.rotation.x = -Math.PI / 2; bench.position.y = -1;
scene.add(bench);

const PX = 2;
const ink = document.createElement('canvas');
ink.width = AREA_W * PX; ink.height = AREA_H * PX;
const ictx = ink.getContext('2d');
const inkTex = new THREE.CanvasTexture(ink);
inkTex.colorSpace = THREE.SRGBColorSpace; inkTex.anisotropy = 8;
const sheet = new THREE.Mesh(new THREE.PlaneGeometry(AREA_W, AREA_H), new THREE.MeshBasicMaterial({ map: inkTex }));
sheet.position.set(0, AREA_TOP - AREA_H / 2, 0);
wallGroup.add(sheet);
function clearInk() { ictx.fillStyle = '#f8f6f1'; ictx.fillRect(0, 0, ink.width, ink.height); inkTex.needsUpdate = true; }
clearInk();

const steel = new THREE.MeshStandardMaterial({ color: '#8d9096', metalness: .6, roughness: .4 });
const brass = new THREE.MeshStandardMaterial({ color: '#c9a24a', metalness: .7, roughness: .35 });
for (const s of [-1, 1]) {
  const pin = new THREE.Mesh(new THREE.CylinderGeometry(5, 5, 14, 20), steel);
  pin.rotation.x = Math.PI / 2; pin.position.set(s * PIN, 0, 7);
  wallGroup.add(pin);
}
const beltMat = new THREE.MeshStandardMaterial({ color: '#17181b', roughness: .8 });
function strip() { const m = new THREE.Mesh(new THREE.BoxGeometry(1, 1.4, 6), beltMat); wallGroup.add(m); return m; }
function place(m, a, b) {
  const d = new THREE.Vector3().subVectors(b, a), len = d.length();
  m.position.copy(a).addScaledVector(d, .5);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(1, 0, 0), d.normalize());
  m.scale.set(len, 1, 1);
}
const belts = { l: strip(), r: strip(), lt: strip(), rt: strip() };
const BELT_TOTAL = 1400, BELT_Z = 38.5, PULLEY_R = 5.1, PULLEY_X = 45;

// =====================================================================
// The bot: printed and bought parts from CAD, plus screws, inserts and wires made here
// =====================================================================
const bot = new THREE.Group();
scene.add(bot);
// the cover and everything hung inside it move as one, so the build steps can turn it over
const coverGroup = new THREE.Group();
bot.add(coverGroup);
const IN_COVER = new Set(['cover', 'pd_trigger', 'oled', 'sd_module', 'encoder', 'esp32']);
const FLIP_STEP = 7, COVER_TOP = 66, FLIPPED_AT = new THREE.Vector3(170, -91, COVER_TOP);
const reg = {};         // name -> { o, home, wire }
const meshesOf = {};    // name -> meshes, for highlighting
const ARM_PIVOT = new THREE.Vector3(0, 30.5, 37.1), PEN_TRAVEL = 6.8;
let armPivot = null, ready = false;

function register(name, o, parent = bot) {
  parent.add(o);
  reg[name] = { o, home: o.position.clone() };
  o.traverse(m => { if (m.isMesh) (meshesOf[name] ||= []).push(m); });
  return o;
}
function screw(len, dir, d = 3, head = 5.5) {
  const g = new THREE.Group(), mat = steel.clone();
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(d / 2, d / 2, len, 14), mat);
  sh.rotation.x = Math.PI / 2; sh.position.z = -len / 2;
  const hd = new THREE.Mesh(new THREE.CylinderGeometry(head / 2, head / 2, d, 18), mat);
  hd.rotation.x = Math.PI / 2; hd.position.z = d / 2;
  g.add(sh, hd);
  g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, -1), new THREE.Vector3(...dir).normalize());
  return g;
}
function setOf(points, make) {
  const g = new THREE.Group();
  for (const p of points) { const m = make(); m.position.set(...p); g.add(m); }
  return g;
}
function insert() { const m = new THREE.Mesh(new THREE.CylinderGeometry(2.5, 2.5, 4, 16), brass.clone()); m.rotation.x = Math.PI / 2; return m; }
function tube(points, colour, r = 1.15) {
  const curve = new THREE.CatmullRomCurve3(points.map(p => new THREE.Vector3(...p)), false, 'catmullrom', .35);
  const m = new THREE.Mesh(new THREE.TubeGeometry(curve, 120, r, 8), new THREE.MeshStandardMaterial({ color: colour, roughness: .6 }));
  m.userData.count = m.geometry.index.count;
  return m;
}

function addHardware() {
  const holes = [[30.5, -133], [-30.5, -133], [30.5, -38], [-30.5, -38]];
  const feet = [[28, 52.2], [-28, 52.2], [31, -143], [-31, -143]];
  const motorHoles = (s) => [-15.5, 15.5].flatMap(dx => [-15.5, 15.5].map(dy => [s * 45 + dx, dy, 27]));
  register('inserts_chassis', setOf([...holes.map(([x, y]) => [x, y, 30]), [53, -8, 34.5], [-53, -8, 34.5]], insert));
  register('motor_screws_left', setOf(motorHoles(-1), () => screw(6, [0, 0, -1])));
  register('motor_screws_right', setOf(motorHoles(1), () => screw(6, [0, 0, -1])));
  register('idler_bolts', setOf([[53, -8, 40.5], [-53, -8, 40.5]], () => screw(10, [0, 0, -1])));
  register('board_screws', setOf(holes.map(([x, y]) => [x, y, 33.6]), () => screw(6, [0, 0, -1])));
  register('servo_screws', setOf([[11.1, 22.25, 37.1], [11.1, 49.75, 37.1]], () => screw(7, [1, 0, 0], 2, 3.8)));
  register('foot_bolts', setOf(feet.map(([x, y]) => [x, y, 62.5]), () => screw(45, [0, 0, -1])));
  register('inserts_feet', setOf(feet.map(([x, y]) => [x, y, 22]), insert));
  // these ride on moving parts
  const pinAt = new THREE.Vector3(-8, 30.5 - 11 * Math.cos(Math.PI / 10), 37.1 - 11 * Math.sin(Math.PI / 10));
  const ps = screw(8, [1, 0, 0]); ps.position.copy(pinAt).sub(ARM_PIVOT);
  register('pin_screw', ps, armPivot);
  const ts = screw(7, [-1, 0, 0], 3, 9); ts.position.set(15, 0, 72);
  register('thumbscrew', ts, reg.pen_sleeve.o);
  const si = insert(); si.rotation.set(0, 0, Math.PI / 2); si.position.set(11.5, 0, 72);
  register('insert_sleeve', si, reg.pen_sleeve.o);
  // wires
  register('wire_left', tube([[-45, -25, 10], [-32, -28.5, 12], [-29, -28.5, 30], [-5, -30.5, 31], [26, -31, 33], [36, -50, 45], [36.5, -110, 46], [31.5, -122, 44]], '#2f63c9'));
  register('wire_right', tube([[45, -25, 10], [32, -28.5, 12], [29, -28.5, 30], [34, -44, 44], [34.5, -98, 46], [31.5, -109, 44]], '#1f8a5b'));
  register('wire_servo', tube([[29.5, 40, 37], [33, 28, 31], [22, -12, 29.5], [0, -25, 30], [-26, -33, 34], [-35, -60, 44], [-30.8, -88, 44]], '#d9821a'));
  register('wire_esp', tube([[-20, 21, 50], [-24, 0, 40], [-30, -24, 33], [-34, -52, 44], [-28.5, -75.5, 44]], '#8a6d1f'));
  register('wire_oled', tube([[8, -70, 61], [-8, -66, 59], [-24, -68, 52], [-28.5, -75.5, 44]], '#7a4fc0'));
  register('wire_wheel', tube([[-25.5, -108, 56], [-27, -100, 52], [-24, -93, 48], [-21.5, -88, 44]], '#c2357f'));
  register('wire_sd', tube([[-5, -106, 62], [-10, -98, 58], [-18, -92, 50], [-21.5, -90, 44]], '#0e8f8f'));
  const pw = new THREE.Group();
  pw.add(tube([[14.5, -124, 56], [20, -100, 55.5], [23, -74, 55], [21, -56.8, 54]], '#cf3a2c', 1.3), tube([[17.5, -124, 56], [23, -100, 55.5], [26, -74, 55], [24.5, -56.8, 54]], '#1d1f23', 1.3));
  register('wire_power', pw);
  for (const n of ['wire_left', 'wire_right', 'wire_servo', 'wire_power', 'wire_oled', 'wire_wheel', 'wire_sd', 'wire_esp']) reg[n].wire = true;
}

new GLTFLoader().load('models/bot.glb', (g) => {
  const root = g.scene.children[0];
  root.rotation.set(0, 0, 0); root.scale.set(1, 1, 1);
  for (const child of [...root.children]) {
    const name = child.userData.name || child.name;
    child.traverse(o => { if (o.isMesh) o.material = o.material.clone(); });
    if (name === 'lift_arm') {
      armPivot = new THREE.Group();
      armPivot.position.copy(ARM_PIVOT);
      child.position.copy(ARM_PIVOT).negate();
      armPivot.add(child);
      register(name, armPivot);
    } else register(name, child, IN_COVER.has(name) ? coverGroup : bot);
  }
  addHardware();
  ready = true;
});

// =====================================================================
// The drawing (coordinates in the drawing area: x right, y down, mm)
// =====================================================================
function buildRoute() {
  const lines = [];
  const m = 30;
  lines.push([[m, m], [AREA_W - m, m], [AREA_W - m, AREA_H - m], [m, AREA_H - m], [m, m]]);
  // ridgelines, front line first, each one hidden where a nearer line stands in front of it
  const n = 22, x0 = 80, x1 = AREA_W - 80, step = 5;
  const horizon = {};
  for (let i = n - 1; i >= 0; i--) {
    const base = 150 + i * 23;
    let run = [];
    const runs = [];
    for (let x = x0; x <= x1; x += step) {
      const u = (x - AREA_W / 2) / 190;
      const env = Math.exp(-u * u);
      const h = env * (38 + 26 * Math.sin(x * .031 + i * 1.7) + 20 * Math.sin(x * .074 - i * .9) + 12 * Math.sin(x * .13 + i * 2.3))
        + 2.2 * Math.sin(x * .05 + i);
      const y = base - Math.max(h, -4);
      if (horizon[x] === undefined || y < horizon[x] - 1.5) { run.push([x, y]); horizon[x] = y; }
      else { if (run.length > 1) runs.push(run); run = []; }
    }
    if (run.length > 1) runs.push(run);
    const flip = (n - 1 - i) % 2;
    for (const r of flip ? runs.reverse() : runs) lines.push(flip ? r.reverse() : r);
  }
  const segs = [];
  let at = [AREA_W / 2, 60], total = 0;
  const add = (a, b, draw) => { const len = Math.hypot(b[0] - a[0], b[1] - a[1]); if (len > 0) { segs.push({ a, b, draw, len, start: total }); total += len; } };
  for (const l of lines) { add(at, l[0], false); for (let i = 1; i < l.length; i++) add(l[i - 1], l[i], true); at = l[l.length - 1]; }
  add(at, [AREA_W / 2, 60], false);
  return { segs, total };
}
const route = buildRoute();
let dist = 0, segIndex = 0, playing = true, manualUp = false, lift = 1;
const pen = { x: AREA_W / 2, y: 60 };
function strokeTo(a, b) {
  ictx.strokeStyle = '#15161a'; ictx.lineWidth = 2.4 * PX; ictx.lineCap = 'round';
  ictx.beginPath(); ictx.moveTo(a[0] * PX, a[1] * PX); ictx.lineTo(b[0] * PX, b[1] * PX); ictx.stroke();
  inkTex.needsUpdate = true;
}
function advance(d) {
  let travel = false;
  while (d > 0 && segIndex < route.segs.length) {
    const s = route.segs[segIndex];
    const here = dist - s.start, step = Math.min(d, s.len - here);
    const p0 = [s.a[0] + (s.b[0] - s.a[0]) * here / s.len, s.a[1] + (s.b[1] - s.a[1]) * here / s.len];
    const t = (here + step) / s.len;
    const p1 = [s.a[0] + (s.b[0] - s.a[0]) * t, s.a[1] + (s.b[1] - s.a[1]) * t];
    if (s.draw) strokeTo(p0, p1); else travel = true;
    pen.x = p1[0]; pen.y = p1[1];
    dist += step; d -= step;
    if (dist >= s.start + s.len - 1e-6) segIndex++;
  }
  return travel;
}
function restart() { dist = 0; segIndex = 0; pen.x = AREA_W / 2; pen.y = 60; clearInk(); }

// =====================================================================
// Pages, views and camera
// =====================================================================
let page = 'overview', view = 'wall', mode = 'wall';
let explodeTarget = 0, explode = 0, follow = false, hideCover = false;
let step = 0, stepT = 0, auto = false;
const lastBot = new THREE.Vector3();
const botWorld = () => new THREE.Vector3(pen.x - AREA_W / 2, AREA_TOP - pen.y, 0);
const benchPt = (x, y, z) => new THREE.Vector3(x, z, -y);     // bot coordinates -> bench scene
let camTween = null;
function camTo(pos, target, instant) {
  if (instant) { camera.position.copy(pos); controls.target.copy(target); camTween = null; return; }
  camTween = { p0: camera.position.clone(), t0: controls.target.clone(), p1: pos, t1: target, t: 0 };
}
function setMode(m) {
  mode = m;
  wallGroup.visible = m === 'wall'; bench.visible = false;   // no ground plane: it hid parts that sit or travel below the deck
  bot.rotation.x = m === 'bench' ? -Math.PI / 2 : 0;
  if (m === 'bench') bot.position.set(0, 0, 0);
}
function setPlaying(p) { playing = p; $('play').textContent = p ? 'Pause' : 'Play'; }
function setView(v) {
  view = v;
  document.querySelectorAll('#simtabs button').forEach(b => b.classList.toggle('on', b.dataset.view === v));
  setMode('wall');
  explodeTarget = v === 'exploded' ? 1 : 0;
  hideCover = v === 'inside';
  const p = botWorld();
  if (v === 'wall') { follow = false; camTo(new THREE.Vector3(0, -560, 2450), new THREE.Vector3(0, -560, 0), true); }
  else {
    follow = true; lastBot.copy(p);
    const off = v === 'exploded' ? [860, 150, 470] : [300, -40, 470];
    const tgt = new THREE.Vector3(p.x, p.y - 45, v === 'exploded' ? 70 : 30);
    camTo(new THREE.Vector3(tgt.x + off[0], p.y - 45 + off[1], off[2]), tgt, true);
  }
  if (v === 'exploded') setPlaying(false);
}
function setStep(k, instant) {
  step = Math.max(0, Math.min(STEPS.length - 1, k)); stepT = 0;
  const s = STEPS[step];
  $('stepCount').textContent = `Step ${step + 1} of ${STEPS.length}`;
  $('stepTitle').textContent = s.title; $('stepText').textContent = s.text;
  $('stepNeeds').innerHTML = `<b>You need</b> ${s.needs}`;
  $('prev').disabled = step === 0; $('next').disabled = step === STEPS.length - 1;
  [...$('stepList').children].forEach((li, i) => { li.className = i === step ? 'on' : i < step ? 'done' : ''; });
  explodeTarget = 0; explode = 0; hideCover = false; follow = false;
  if (s.wall) {
    setMode('wall'); restart();
    pen.x = AREA_W / 2; pen.y = 300;
    const p = botWorld();
    camTo(new THREE.Vector3(p.x + 520, p.y + 260, 1500), new THREE.Vector3(p.x, p.y + 220, 0), true);
  } else {
    const was = mode;
    setMode('bench');
    const [t, o] = s.cam, tgt = benchPt(...t);
    camTo(new THREE.Vector3(tgt.x + o[0] * 1.15, tgt.y + o[1] * 1.15, tgt.z + o[2] * 1.15), tgt, instant || was !== 'bench');
  }
}
function showPage(name) {
  if (!$('p-' + name)) name = 'overview';
  page = name;
  document.querySelectorAll('.page').forEach(p => p.classList.toggle('on', p.id === 'p-' + name));
  document.querySelectorAll('#nav .links a').forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + name));
  const slot = document.querySelector('.page.on .slot');
  if (slot) slot.appendChild(viewEl);
  $('readout').style.display = name === 'overview' ? '' : 'none';
  auto = false; $('auto').textContent = 'Play all';
  if (name === 'overview') { restart(); setView('wall'); setPlaying(true); }
  if (name === 'parts') {
    setMode('bench'); follow = false; explodeTarget = 0; hideCover = false;
    $('partsExplode').classList.remove('on'); $('partsCover').classList.remove('on');
    const tgt = benchPt(0, -45, 30);
    camTo(new THREE.Vector3(tgt.x + 170, tgt.y + 430, tgt.z + 330), tgt, true);
  }
  if (name === 'build') setStep(step, true);
  window.scrollTo(0, 0);
}
const route0 = () => showPage((location.hash || '#overview').slice(1).replace(/[^a-z]/g, '') || 'overview');
window.addEventListener('hashchange', route0);

document.querySelectorAll('#simtabs button').forEach(b => b.onclick = () => setView(b.dataset.view));
$('play').onclick = () => setPlaying(!playing);
$('restart').onclick = () => { restart(); setPlaying(true); };
$('pen').onclick = (e) => { manualUp = !manualUp; e.target.textContent = manualUp ? 'Lower pen' : 'Lift pen'; };
$('partsExplode').onclick = (e) => { explodeTarget = explodeTarget ? 0 : 1; e.target.classList.toggle('on', !!explodeTarget); };
$('partsCover').onclick = (e) => { hideCover = !hideCover; e.target.classList.toggle('on', hideCover); };
$('prev').onclick = () => { auto = false; $('auto').textContent = 'Play all'; setStep(step - 1); };
$('next').onclick = () => { auto = false; $('auto').textContent = 'Play all'; setStep(step + 1); };
$('replay').onclick = () => setStep(step);
$('auto').onclick = () => { auto = !auto; $('auto').textContent = auto ? 'Stop' : 'Play all'; if (auto) setStep(step === STEPS.length - 1 ? 0 : step); };
STEPS.forEach((s, i) => { const li = document.createElement('li'); li.textContent = s.title; li.onclick = () => { auto = false; $('auto').textContent = 'Play all'; setStep(i); }; $('stepList').appendChild(li); });
const speedEl = $('speed');

// highlight from the parts list
let hot = [];
function cool() { hot.forEach(m => m.material.emissive.set(0)); hot = []; partsEl.querySelectorAll('tr.hot').forEach(t => t.classList.remove('hot')); }
partsEl.addEventListener('mouseover', (e) => {
  const tr = e.target.closest('tr[data-n]');
  cool();
  if (!tr || !tr.dataset.n) return;
  tr.classList.add('hot');
  for (const n of tr.dataset.n.split(',')) for (const m of meshesOf[n] || []) { m.material.emissive.set('#c2410c'); m.material.emissiveIntensity = .9; hot.push(m); }
});
partsEl.addEventListener('mouseleave', cool);

// =====================================================================
// Frame
// =====================================================================
const ease = (u) => u < 0 ? 0 : u > 1 ? 1 : u * u * (3 - 2 * u);
const stepEnd = STEPS.map((_, i) => Math.max(1.2, ...Object.values(STAGES).flat().filter(g => g.s === i).map(g => (g.d || 0) + 1.4)));
function resize() {
  const w = canvas.clientWidth, h = canvas.clientHeight, r = renderer.getPixelRatio();
  if (w && (canvas.width !== Math.floor(w * r) || canvas.height !== Math.floor(h * r))) {
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
}
const clock = new THREE.Clock();
const tmp = new THREE.Vector3();
function frame() {
  requestAnimationFrame(frame);
  const dt = Math.min(clock.getDelta(), .05);
  if (!viewEl.parentElement.classList.contains('slot') || !canvas.clientWidth) return;
  resize();
  const building = page === 'build', onWall = mode === 'wall';

  // the drawing only runs on the overview
  let travelling = true;
  if (page === 'overview' && playing && ready && !manualUp) {
    const next = route.segs[segIndex];
    const wantUp = next ? !next.draw : true;
    if (Math.abs(lift - (wantUp ? 1 : 0)) < .05) travelling = advance(speedEl.value * 25 * dt);
    else travelling = wantUp;
    if (segIndex >= route.segs.length) travelling = true;
  }
  const liftTarget = page !== 'overview' ? 0 : (manualUp || travelling) ? 1 : 0;
  lift += Math.sign(liftTarget - lift) * Math.min(Math.abs(liftTarget - lift), dt * 6);
  explode += (explodeTarget - explode) * Math.min(1, dt * 5);

  if (building) {
    stepT += dt;
    if (auto && stepT > stepEnd[step] + 1.6) { if (step < STEPS.length - 1) setStep(step + 1); else { auto = false; $('auto').textContent = 'Play all'; } }
  }

  if (onWall) {
    const p = botWorld();
    p.z = 95 * explode;          // exploded: stand the bot off the wall so nothing is pushed behind it
    bot.position.copy(p);
    if (follow) { const d = p.clone().sub(lastBot); camera.position.add(d); controls.target.add(d); }
    lastBot.copy(p);
  }
  if (camTween) {
    camTween.t = Math.min(1, camTween.t + dt / .8);
    const u = ease(camTween.t);
    camera.position.lerpVectors(camTween.p0, camTween.p1, u);
    controls.target.lerpVectors(camTween.t0, camTween.t1, u);
    if (camTween.t >= 1) camTween = null;
  }

  if (ready) {
    for (const [name, r] of Object.entries(reg)) {
      let vis = true, drawn = 1;
      tmp.set(0, 0, (EXPLODE[name] || 0) * explode);
      if (name === 'pen_sleeve' || name === 'marker') tmp.z += lift * PEN_TRAVEL;
      if (building) {
        const st = (STAGES[name] || []).filter(g => g.s <= step);
        if (!st.length) vis = false;
        else {
          const g = st[st.length - 1], from = g.from || [0, 0, 0], to = g.to || [0, 0, 0];
          const u = g.s < step ? 1 : ease((stepT - (g.d || 0)) / (g.draw ? 1.4 : 1.1));
          if (g.s === step && stepT < (g.d || 0)) vis = false;
          tmp.x += from[0] + (to[0] - from[0]) * u; tmp.y += from[1] + (to[1] - from[1]) * u; tmp.z += from[2] + (to[2] - from[2]) * u;
          if (g.draw) drawn = u;
        }
      } else {
        if (!CAD_PARTS.has(name) && explode > .03) vis = false;       // screws and wires are not pulled apart
        if (hideCover && WITH_COVER.has(name)) vis = false;
      }
      r.o.visible = vis;
      r.o.position.copy(r.home).add(tmp);
      if (r.wire) r.o.traverse(m => { if (m.isMesh) m.geometry.setDrawRange(0, Math.floor(m.userData.count * drawn / 3) * 3); });
    }
    armPivot.rotation.x = -lift * 36 * Math.PI / 180;
    // cover turned over beside the chassis for the fit-out step, then swung back on in the next one
    let flip = 0, hop = 0;
    if (building && step === FLIP_STEP) flip = 1;
    else if (building && step === FLIP_STEP + 1) { const u = ease(stepT / 1.8); flip = 1 - u; hop = Math.sin(Math.PI * u) * 150; }
    coverGroup.rotation.x = Math.PI * flip;
    coverGroup.position.copy(FLIPPED_AT).multiplyScalar(flip);
    coverGroup.position.z += hop;
  }

  if (onWall) {
    const p = bot.position, len = {};
    for (const [k, s] of [['l', -1], ['r', 1]]) {
      const c = new THREE.Vector3(p.x + s * PULLEY_X, p.y, p.z + BELT_Z + (EXPLODE.pulley_left * explode));
      const pin = new THREE.Vector3(s * PIN, 0, 9);
      const d = new THREE.Vector2(pin.x - c.x, pin.y - c.y).normalize();
      const n = s < 0 ? new THREE.Vector2(d.y, -d.x) : new THREE.Vector2(-d.y, d.x);
      const t = new THREE.Vector3(c.x + n.x * PULLEY_R, c.y + n.y * PULLEY_R, c.z);
      place(belts[k], pin, t);
      len[k] = pin.distanceTo(t);
      const top = new THREE.Vector3(c.x + s * 9.5, c.y - 6, c.z);
      place(belts[k + 't'], top, new THREE.Vector3(top.x, top.y - Math.max(40, BELT_TOTAL - len[k] - 20), c.z));
    }
    $('rl').textContent = len.l.toFixed(0) + ' mm';
    $('rr').textContent = len.r.toFixed(0) + ' mm';
    $('rp').textContent = `${pen.x.toFixed(0)}, ${pen.y.toFixed(0)} mm ${lift > .5 ? 'up' : 'down'}`;
    $('rd').textContent = Math.round(100 * dist / route.total) + ' %';
  }
  controls.update();
  renderer.render(scene, camera);
}
route0();
frame();
window.__sim = { setView, restart, setPlaying, setStep, setT: (t) => { stepT = t; }, skip: (f) => { while (dist < route.total * f && segIndex < route.segs.length) advance(50); } };
