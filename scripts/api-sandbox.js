/**
 * API Sandbox — componente reutilizável para testar endpoints REST no browser.
 * Uso: new ApiSandbox(containerEl, config)
 */
export async function readResponseText(response) {
  // O corpo só pode ser lido uma vez; gateways podem responder HTML em caso de erro.
  const text = await response.text();
  try {
    return JSON.stringify(JSON.parse(text), null, 2);
  } catch {
    return text;
  }
}

const SLOW_AFTER = 5_000;
const TIME_LIMIT = 120_000;

export async function sendRequest(url, options, { controller, onSlow, slowAfter = SLOW_AFTER, limit = TIME_LIMIT, fetchImpl = fetch }) {
  const slow = setTimeout(onSlow, slowAfter);
  const timer = setTimeout(() => controller.abort(new DOMException('Tempo esgotado', 'TimeoutError')), limit);
  try {
    const response = await fetchImpl(url, { ...options, signal: controller.signal });
    return { status: response.status, ok: response.ok, text: await readResponseText(response) };
  } finally {
    clearTimeout(slow);
    clearTimeout(timer);
  }
}

export class ApiSandbox {
  constructor(container, { baseUrl, endpoints, contentType = 'application/json' }) {
    this.container = container;
    this.baseUrl = baseUrl;
    this.contentType = contentType;
    this.endpoints = endpoints;
    this.selected = endpoints[0];
    this._render();
  }

  _render() {
    this.container.innerHTML = `
      <div class="sandbox">
        <div class="sandbox-sidebar">
          <p class="sandbox-label">Endpoints</p>
          <div class="sandbox-nav" id="sb-nav" role="group" aria-label="Endpoints disponíveis"></div>
        </div>
        <div class="sandbox-main">
          <div class="sandbox-request-bar">
            <span class="sb-method" id="sb-method"></span>
            <span class="sb-url" id="sb-url"></span>
            <button class="btn btn-primary sb-send" id="sb-send">Enviar</button>
          </div>
          <div class="sandbox-body" id="sb-body-wrap" hidden>
            <label class="sandbox-label" for="sb-body">Corpo da requisição (JSON)</label>
            <textarea class="sb-textarea" id="sb-body" rows="6" spellcheck="false"></textarea>
          </div>
          <div class="sandbox-params" id="sb-params-wrap" hidden>
            <p class="sandbox-label">Parâmetros da consulta</p>
            <div id="sb-params"></div>
          </div>
          <div class="sandbox-wait" role="status">
            <span id="sb-wait"></span><span id="sb-elapsed" aria-hidden="true"></span>
          </div>
          <div class="sandbox-response" id="sb-response" hidden>
            <div class="sandbox-response-header" role="status">
              <p class="sandbox-label">Resposta</p>
              <span class="sb-status" id="sb-status"></span>
              <span class="sb-time" id="sb-time"></span>
            </div>
            <pre class="sb-pre" id="sb-output"></pre>
          </div>
          <div class="sandbox-error" id="sb-error" role="alert" hidden>
            <p class="sandbox-label">Erro</p>
            <pre class="sb-pre" id="sb-error-msg"></pre>
          </div>
        </div>
      </div>`;

    this._buildNav();
    this._selectEndpoint(this.selected);
    document.getElementById('sb-send').addEventListener('click', () => this._send());
  }

  _buildNav() {
    const nav = document.getElementById('sb-nav');
    this.endpoints.forEach(ep => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'sb-nav-btn';
      btn.dataset.id = ep.id;
      const badge = document.createElement('span');
      badge.className = `sb-badge sb-badge-${String(ep.method || '').toLowerCase().replace(/[^a-z]/g, '')}`;
      badge.textContent = ep.method || '';
      const label = document.createElement('span');
      label.className = 'sb-nav-label';
      label.textContent = ep.label || '';
      btn.append(badge, label);
      btn.addEventListener('click', () => this._selectEndpoint(ep));
      nav.appendChild(btn);
    });
  }

  _finish() {
    clearInterval(this.counter);
    this.pending = null;
    document.getElementById('sb-wait').textContent = '';
    document.getElementById('sb-elapsed').textContent = '';
    const btn = document.getElementById('sb-send');
    btn.textContent = 'Enviar';
    btn.disabled = false;
  }

  _selectEndpoint(ep) {
    this.pending?.abort();
    this._finish();
    this.selected = ep;

    // Highlight nav
    document.querySelectorAll('.sb-nav-btn').forEach(b => {
      const active = b.dataset.id === ep.id;
      b.classList.toggle('active', active);
      b.setAttribute('aria-pressed', String(active));
    });

    // Method + URL
    document.getElementById('sb-method').textContent = ep.method;
    document.getElementById('sb-method').className = `sb-method sb-method-${ep.method.toLowerCase()}`;
    document.getElementById('sb-url').textContent = `${this.baseUrl}${ep.path}`;

    // Body
    const bodyWrap = document.getElementById('sb-body-wrap');
    const bodyEl = document.getElementById('sb-body');
    if (ep.body) {
      bodyWrap.hidden = false;
      bodyEl.value = JSON.stringify(ep.body, null, 2);
    } else {
      bodyWrap.hidden = true;
      bodyEl.value = '';
    }

    // Query params
    const paramsWrap = document.getElementById('sb-params-wrap');
    const paramsEl = document.getElementById('sb-params');
    if (ep.params && ep.params.length) {
      paramsWrap.hidden = false;
      paramsEl.replaceChildren();
      ep.params.forEach((p) => {
        const row = document.createElement('div');
        row.className = 'sb-param-row';
        const label = document.createElement('label');
        label.className = 'sb-param-label';
        label.textContent = `${p.name || ''}${p.required ? ' *' : ''}`;
        const input = document.createElement('input');
        input.className = 'sb-param-input';
        input.id = `sb-param-${p.name || ''}`;
        label.htmlFor = input.id;
        input.dataset.param = p.name || '';
        input.type = ['text', 'number', 'email', 'url'].includes(p.type) ? p.type : 'text';
        input.value = p.default ?? '';
        input.placeholder = p.placeholder || '';
        const description = document.createElement('span');
        description.className = 'sb-param-desc';
        description.textContent = p.description || '';
        row.append(label, input, description);
        paramsEl.appendChild(row);
      });
    } else {
      paramsWrap.hidden = true;
    }

    // Clear response
    document.getElementById('sb-response').hidden = true;
    document.getElementById('sb-error').hidden = true;
  }

  async _send() {
    const ep = this.selected;
    const btn = document.getElementById('sb-send');
    btn.textContent = 'Enviando…';
    btn.disabled = true;

    // Build URL with query params
    let url = `${this.baseUrl}${ep.path}`;
    if (ep.params && ep.params.length) {
      const qs = ep.params.map(p => {
        const input = document.querySelector(`[data-param="${p.name}"]`);
        const val = input ? input.value.trim() : '';
        return val ? `${encodeURIComponent(p.name)}=${encodeURIComponent(val)}` : '';
      }).filter(Boolean).join('&');
      if (qs) url += `?${qs}`;
    }

    const opts = { method: ep.method, headers: {} };
    if (ep.body) {
      try {
        opts.body = document.getElementById('sb-body').value;
        opts.headers['Content-Type'] = this.contentType;
        JSON.parse(opts.body); // validate
      } catch {
        this._showError('JSON inválido no body da requisição.');
        this._finish();
        return;
      }
    }

    const controller = new AbortController();
    this.pending = controller;
    document.getElementById('sb-response').hidden = true;
    document.getElementById('sb-error').hidden = true;

    const t0 = performance.now();
    const onSlow = () => {
      // O contador fica fora da leitura de tela para não ser anunciado a cada segundo.
      document.getElementById('sb-wait').textContent = 'O serviço pode estar iniciando. Isso pode levar mais de um minuto.';
      this.counter = setInterval(() => {
        document.getElementById('sb-elapsed').textContent = ` ${Math.round((performance.now() - t0) / 1000)} s`;
      }, 1000);
    };
    try {
      const res = await sendRequest(url, opts, { controller, onSlow });
      if (this.pending !== controller) return;
      const ms = Math.round(performance.now() - t0);

      document.getElementById('sb-status').textContent = res.status;
      document.getElementById('sb-status').className = `sb-status ${res.ok ? 'sb-status-ok' : 'sb-status-err'}`;
      document.getElementById('sb-time').textContent = `${ms}ms`;
      document.getElementById('sb-output').textContent = res.text;
      document.getElementById('sb-response').hidden = false;
      document.getElementById('sb-error').hidden = true;
    } catch (err) {
      if (this.pending !== controller) return;
      this._showError(err.name === 'TimeoutError'
        ? 'O serviço não respondeu em dois minutos. Tente de novo ou peça uma demonstração pelo contato.'
        : `Não foi possível chamar a API (${err.message}). Tente de novo em alguns minutos.`);
    }

    this._finish();
  }

  _showError(msg) {
    document.getElementById('sb-error-msg').textContent = msg;
    document.getElementById('sb-error').hidden = false;
    document.getElementById('sb-response').hidden = true;
  }
}
