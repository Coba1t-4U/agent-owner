const uploadForm = document.querySelector('#dss-import');
const runForm = document.querySelector('#dss-recompute');
const convertForm = document.querySelector('#dss-convert');

async function send(path, value) {
  const response = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' },
                                      body: JSON.stringify(value) });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error);
  return data;
}

function status(form, text) {
  form.querySelector('[role="status"]').textContent = text;
}

if (uploadForm) {
  uploadForm.elements.scripts.addEventListener('change', () => {
    const names = Array.from(uploadForm.elements.scripts.files, file => file.name);
    const entry = uploadForm.elements.entry;
    entry.replaceChildren(new Option('选择入口脚本', ''));
    for (const name of names) entry.add(new Option(name, name));
    const likely = names.find(name => /^(master\.dss|ieee13nodeckt\.dss)$/i.test(name)) ?? names[0];
    if (likely) entry.value = likely;
  });
  uploadForm.addEventListener('submit', async event => {
    event.preventDefault();
    const button = event.submitter;
    button.disabled = true;
    status(uploadForm, '正在导入并复算基础潮流…');
    try {
      const list = Array.from(uploadForm.elements.scripts.files);
      if (list.length > 100 || list.reduce((n, file) => n + file.size, 0) > 7 * 1024 * 1024) {
        throw new Error('最多选 100 份 DSS 文件，浏览器上传请控制在 7 MB 以内。');
      }
      const entries = await Promise.all(list.map(async file => [file.name, await file.text()]));
      if (new Set(entries.map(([name]) => name.toLowerCase())).size !== entries.length) {
        throw new Error('请移除重复文件名。');
      }
      const data = await send('/import-dss', {title: uploadForm.elements.title.value,
        entry: uploadForm.elements.entry.value, files: Object.fromEntries(entries)});
      location.assign('/kb?tab=dss&native=' + encodeURIComponent(data.key));
    } catch (error) {
      status(uploadForm, error.message);
      button.disabled = false;
    }
  });
}

if (runForm) {
  runForm.addEventListener('submit', async event => {
    event.preventDefault();
    event.submitter.disabled = true;
    status(runForm, '正在使用本地 OpenDSS 复算…');
    try {
      const result = await send('/recompute-dss', {key: runForm.elements.key.value});
      status(runForm, '潮流已收敛 · ' + result.bus_count + ' 个母线 · ' + result.phase_node_count
                      + ' 个相节点 · 最低带电电压 ' + Number(result.energized_voltage_min).toFixed(5) + ' p.u.');
    } catch (error) {
      status(runForm, error.message);
    } finally {
      event.submitter.disabled = false;
    }
  });
}

if (convertForm) {
  convertForm.addEventListener('submit', async event => {
    event.preventDefault();
    event.submitter.disabled = true;
    status(convertForm, '正在生成网架并核对逐相基础潮流…');
    try {
      const data = await send('/convert-dss', Object.fromEntries(new FormData(convertForm)));
      location.assign('/task-form?model=' + encodeURIComponent(data.model));
    } catch (error) {
      status(convertForm, error.message);
      event.submitter.disabled = false;
    }
  });
}
