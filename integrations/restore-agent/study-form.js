const form = document.querySelector('#study-form');
const status = document.querySelector('#study-status');
const submit = form.querySelector('[value="run"]');
const validate = form.querySelector('[value="validate"]');
let requestRevision = 0;

form.addEventListener('change', event => {
  requestRevision += 1;
  submit.disabled = true;
  status.replaceChildren();
  if (event.target.matches('[data-boundary]')) {
    for (const name of ['snapshot_verified', 'fault_confirmed', 'isolation_confirmed', 'grounding_confirmed']) {
      form.elements[name].checked = false;
    }
  }
});

for (const filter of form.querySelectorAll('[data-filter]')) {
  filter.addEventListener('input', () => {
    const query = filter.value.trim().toLowerCase();
    for (const row of document.querySelectorAll(filter.dataset.filter)) {
      row.hidden = !row.dataset.label.toLowerCase().includes(query);
    }
  });
}

form.addEventListener('submit', async event => {
  event.preventDefault();
  const revision = requestRevision;
  const value = new FormData(form);
  const action = event.submitter.value;
  const request = { model: value.get('model'), action };
  for (const key of ['study_name','fault_branch','source_ref','observed_at','received_at','start','end',
                     'permission_ref','permission_valid_until']) {
    request[key] = value.get(key);
  }
  for (const key of ['snapshot_verified','fault_confirmed','isolation_confirmed','grounding_confirmed']) {
    request[key] = value.has(key);
  }
  for (const key of ['target_load_ids','essential_load_ids','required_checks','allowed_ties']) {
    request[key] = value.getAll(key);
  }
  for (const key of ['must_open','forbidden_buses']) {
    request[key] = value.get(key).split(/[\s,，、]+/u).filter(Boolean);
  }
  for (const key of ['max_candidates','solve_time_s']) {
    request[key] = Number(value.get(key));
  }
  request.branches = Object.fromEntries(Array.from(form.querySelectorAll('select[data-branch]'),
                                                        select => [select.dataset.branch, select.value]));
  submit.disabled = true;
  validate.disabled = true;
  status.textContent = action === 'run' ? '正在运行恢复分析…' : '正在预检…';
  try {
    const response = await fetch('/study-task', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    });
    const data = await response.json();
    if (revision !== requestRevision) return;
    if (!response.ok) throw new Error(data.error);
    if (data.run_id) {
      location.assign('/tasks?run=' + encodeURIComponent(data.run_id));
      return;
    }
    if (data.status === 'ready') {
      status.textContent = '预检通过，可以提交恢复分析。';
      submit.disabled = false;
      return;
    }
    status.textContent = '预检发现以下问题';
    const list = document.createElement('ul');
    for (const issue of data.issues) {
      const row = document.createElement('li');
      row.textContent = issue.field + ' · ' + issue.detail;
      list.append(row);
    }
    status.append(list);
  } catch (error) {
    if (revision === requestRevision) status.textContent = error.message;
  } finally {
    validate.disabled = false;
  }
});
