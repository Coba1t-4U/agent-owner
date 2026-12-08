const host = document.querySelector('#replay');
const status = document.querySelector('#replay-status');
const canvas = document.querySelector('#feeder-graph');
const steps = document.querySelector('#replay-state');
const candidates = document.querySelector('#replay-candidate');
const devices = document.querySelector('#replay-device');
const panel = document.querySelector('#replay-evidence');

const query = new URLSearchParams({ run: host.dataset.run, candidate: host.dataset.candidate });
const namespace = 'http://www.w3.org/2000/svg';
const captions = { voltage_min: '电压下限', voltage_max: '电压上限', thermal: '线路电流',
                   source_p: '电源有功', source_q: '电源无功', source_capacity: '电源视在功率' };
const numbers = new Intl.NumberFormat('zh-CN', { maximumFractionDigits: 5 });
const records = new Map();
const evidenceRequests = new AbortController();
let replay;
let state;
let selected;
let pendingEvidence;
let initialView;
let view;
let drag;

function element(name, attributes) {
  const result = document.createElementNS(namespace, name);
  for (const [key, value] of Object.entries(attributes)) result.setAttribute(key, String(value));
  return result;
}

function register(kind, object, shape) {
  const key = kind + '|' + object.id;
  records.set(key, { kind, object, shape });
  shape.dataset.device = key;
  const title = element('title', {});
  title.textContent = object.id;
  shape.append(title);
  devices.add(new Option(object.id + (kind === 'bus' ? ' · 母线' : kind === 'source' ? ' · 电源' : ' · 支路'), key));
  canvas.append(shape);
}

async function json(path, params, signal) {
  const response = await fetch(path + '?' + params.toString(), { signal });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error);
  return data;
}

function setView() {
  canvas.setAttribute('viewBox', [view.x, view.y, view.width, view.height].join(' '));
}

function step() {
  state = replay.states.find(item => item.id === steps.value);
  const energized = new Set(state.energized);
  const restored = new Set(state.restored);
  const closed = new Set(state.closed);
  const failed = new Set(state.failed.map(([kind, id]) => kind + '|' + id));
  for (const [key, { kind, object, shape }] of records) {
    const live = kind === 'branch' ? closed.has(object.id) && energized.has(object.from) && energized.has(object.to)
                                  : energized.has(kind === 'source' ? object.bus : object.id);
    const recovered = kind === 'branch' ? live && (restored.has(object.from) || restored.has(object.to))
                                       : kind === 'bus' && restored.has(object.id);
    const fault = kind === 'branch' ? object.id === replay.fault : kind === 'bus' && replay.forbidden.includes(object.id);
    shape.setAttribute('class', [
      'feeder-' + kind, live ? 'energized' : 'outage', recovered ? 'restored' : '',
      fault ? 'fault' : '', failed.has(key) ? 'violation' : '', selected === key ? 'selected' : '',
    ].join(' '));
  }
  status.textContent = state.label + ' · ' + numbers.format(state.seconds) + ' 秒 · 已带电 '
    + state.energized.length + ' 个母线 · 本方案新增带电 ' + state.restored.length + ' 个';
  showDevice();
}

function infoLine(text) {
  const row = document.createElement('p');
  row.textContent = text;
  return row;
}

function metadata({ kind, object }) {
  if (kind === 'branch') {
    return '端点 ' + object.from + ' → ' + object.to + ' · 相别 ' + object.phases.join('/')
      + ' · ' + (state.closed.includes(object.id) ? '闭合' : '断开') + ' · 电流限值 ' + object.ampacity_a + ' A';
  }
  if (kind === 'source') return '参考源母线 ' + object.bus + ' · ' + (object.available ? '可用' : '不可用');
  const availableLoads = replay.loads.filter(load => load.bus === object.id);
  const served = new Set(state.served);
  return '相别 ' + object.phases.join('/') + ' · ' + (state.energized.includes(object.id) ? '带电' : '失电')
    + ' · 负荷已供 ' + availableLoads.filter(load => served.has(load.id)).length + '/' + availableLoads.length;
}

async function showDevice() {
  pendingEvidence?.abort();
  panel.replaceChildren();
  const record = records.get(selected);
  if (!record) {
    panel.append(infoLine('选择母线、线路或电源查看本状态的校核值。'));
    return;
  }
  const heading = document.createElement('h2');
  heading.textContent = record.object.id;
  panel.append(heading, infoLine(metadata(record)));
  if (!replay.candidate) {
    panel.append(infoLine('该状态没有归档潮流校核。'));
    return;
  }
  const parameters = new URLSearchParams(query);
  parameters.set('candidate', replay.candidate);
  parameters.set('kind', record.kind);
  parameters.set('object', record.object.id);
  parameters.set('state', state.id);
  const request = new AbortController();
  pendingEvidence = request;
  const loading = infoLine('正在读取校核证据…');
  panel.append(loading);
  try {
    const rows = await json('/topology-evidence', parameters, request.signal);
    if (request.signal.aborted) return;
    loading.remove();
    if (rows.length === 0) {
      panel.append(infoLine('本状态无此设备的潮流证据。'));
      return;
    }
    const table = document.createElement('table');
    const head = table.createTHead().insertRow();
    for (const label of ['检查项', '相别 / 端子', '计算值', '限值', '结论', '证据编号']) {
      const cell = document.createElement('th');
      cell.textContent = label;
      head.append(cell);
    }
    const body = table.createTBody();
    for (const row of rows) {
      const tr = body.insertRow();
      const quantity = value => value === null ? '待判定' : numbers.format(value) + ' ' + row.unit;
      for (const value of [captions[row.check], (row.phase ?? '-') + ' / ' + (row.terminal ?? '-'),
                           quantity(row.value), quantity(row.limit),
                           { pass: '通过', fail: '越限', pending: '待判定' }[row.verdict], row.evidence_ref]) {
        tr.insertCell().textContent = value;
      }
    }
    panel.append(table);
  } catch (error) {
    if (!request.signal.aborted) loading.textContent = error.message;
  }
}

function zoom(factor, centerX, centerY) {
  const width = Math.min(initialView.width * 2, Math.max(55, view.width * factor));
  const applied = width / view.width;
  view.x = centerX + (view.x - centerX) * applied;
  view.y = centerY + (view.y - centerY) * applied;
  view.width = width;
  view.height *= applied;
  setView();
}

function point(event) {
  const matrix = canvas.getScreenCTM();
  return new DOMPoint(event.clientX, event.clientY).matrixTransform(matrix.inverse());
}

async function start() {
  replay = await json('/run-topology-data', query, evidenceRequests.signal);
  if (!replay.buses.length) throw new Error('冻结模型没有母线');
  const points = new Map(replay.buses.map(bus => [bus.id, bus]));
  const width = Math.max(450, ...replay.buses.map(bus => bus.x + 38));
  const height = Math.max(220, ...replay.buses.map(bus => bus.y + 36));
  initialView = { x: 0, y: 0, width, height };
  view = { ...initialView };
  setView();
  for (const branch of replay.branches) {
    const a = points.get(branch.from);
    const b = points.get(branch.to);
    register('branch', branch, element('line', { x1: a.x, y1: a.y, x2: b.x, y2: b.y }));
  }
  for (const bus of replay.buses) {
    register('bus', bus, element('circle', { cx: bus.x, cy: bus.y, r: 5 }));
  }
  for (const src of replay.sources) {
    const bus = points.get(src.bus);
    register('source', src, element('rect', { x: bus.x - 13, y: bus.y - 15, width: 9, height: 9, rx: 1 }));
  }
  if (replay.buses.length <= 120) {
    for (const bus of replay.buses) {
      const label = element('text', { x: bus.x + 8, y: bus.y - 7, class: 'feeder-label' });
      label.textContent = bus.id;
      canvas.append(label);
    }
  }
  for (const frame of replay.states) steps.add(new Option(frame.label, frame.id));
  for (const candidate of replay.candidates) candidates.add(new Option(candidate.id + ' · ' + candidate.tie, candidate.id));
  candidates.value = replay.candidate;
  candidates.disabled = replay.candidates.length === 0;
  steps.addEventListener('change', step);
  candidates.addEventListener('change', () => {
    const params = new URLSearchParams(query);
    params.set('candidate', candidates.value);
    location.assign('/topology-replay?' + params);
  });
  devices.addEventListener('change', () => {
    selected = devices.value;
    const record = records.get(selected);
    if (record) {
      const node = record.object;
      const center = record.kind === 'bus' ? node : points.get(node.bus ?? node.from);
      if (center && initialView.width > 700) {
        view = { x: center.x - 300, y: center.y - 170, width: 600, height: 340 };
        setView();
      }
    }
    step();
  });
  canvas.addEventListener('click', event => {
    if (drag?.moved) return;
    const target = event.target.closest('[data-device]');
    if (target) {
      selected = target.dataset.device;
      devices.value = selected;
      step();
    }
  });
  canvas.addEventListener('pointerdown', event => {
    if (event.button === 0) drag = { x: event.clientX, y: event.clientY, moved: false };
  });
  canvas.addEventListener('pointermove', event => {
    if (!drag || (event.buttons & 1) === 0) return;
    if (Math.hypot(event.clientX - drag.x, event.clientY - drag.y) < 3 && !drag.moved) return;
    drag.moved = true;
    const here = point(event);
    const previous = point({ clientX: drag.x, clientY: drag.y });
    view.x += previous.x - here.x;
    view.y += previous.y - here.y;
    drag.x = event.clientX;
    drag.y = event.clientY;
    setView();
  });
  host.querySelector('[data-zoom-in]').addEventListener('click', () =>
    zoom(.72, view.x + view.width/2, view.y + view.height/2));
  host.querySelector('[data-zoom-out]').addEventListener('click', () =>
    zoom(1.4, view.x + view.width/2, view.y + view.height/2));
  host.querySelector('[data-zoom-reset]').addEventListener('click', () => { view = { ...initialView }; setView(); });
  host.querySelector('[data-next-state]').addEventListener('click', () => {
    steps.selectedIndex = (steps.selectedIndex + 1) % steps.options.length;
    step();
  });
  step();
}

start().catch(error => { status.textContent = error.message; });
