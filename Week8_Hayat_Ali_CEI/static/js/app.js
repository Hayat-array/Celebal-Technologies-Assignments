/**
 * app.js – Main application entry point.
 * Handles authentication, settings, theme application, and chat bootstrap.
 */

import { initChat } from './chat.js';
import { initUpload } from './upload.js';

const API_BASE = '/api';
const SETTINGS_KEY = 'claudex_settings';
const THEME_KEY = 'claudex_theme';
const SESSION_KEY = 'nexus_session_id';

const DEFAULT_SETTINGS = {
  provider: 'groq',
  model: 'llama-3.3-70b-versatile',
  temperature: 0.3,
  theme: 'dark',
};

const MODEL_OPTIONS = {
  groq: [
    'llama-3.3-70b-versatile',
    'llama-3.1-70b-versatile',
    'mixtral-8x7b-32768',
  ],
  openai: [
    'gpt-4o',
    'gpt-4o-mini',
    'gpt-4.1-mini',
  ],
  gemini: [
    'gemini-1.5-flash',
    'gemini-1.5-pro',
    'gemini-2.0-flash',
  ],
};

const state = {
  sessionId: null,
  user: null,
  settings: { ...DEFAULT_SETTINGS },
  chatBootstrapped: false,
};

function generateSessionId() {
  const stored = sessionStorage.getItem(SESSION_KEY);
  if (stored) return stored;
  const id = 'sess-' + Date.now() + '-' + Math.random().toString(36).slice(2, 10);
  sessionStorage.setItem(SESSION_KEY, id);
  return id;
}

function apiRequest(path, options = {}) {
  return fetch(`${API_BASE}${path}`, {
    credentials: 'same-origin',
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
  });
}

function showSection(id, visible) {
  const element = document.getElementById(id);
  if (!element) return;
  element.classList.toggle('is-hidden', !visible);
  element.setAttribute('aria-hidden', String(!visible));
}

function getModelOptions(provider) {
  return MODEL_OPTIONS[provider] || MODEL_OPTIONS.groq;
}

function updateProviderDisplay(provider, model) {
  const display = document.getElementById('provider-display');
  if (display) {
    display.textContent = `${String(provider || 'groq').toUpperCase()} · ${model || ''}`.trim();
  }
}

function applyTheme(theme, persist = true) {
  const nextTheme = ['dark', 'light', 'cyberpunk'].includes(theme) ? theme : 'dark';
  document.body.dataset.theme = nextTheme;
  document.body.classList.toggle('light-mode', nextTheme === 'light');
  document.body.classList.toggle('dark-mode', nextTheme !== 'light');
  document.body.classList.toggle('cyberpunk-mode', nextTheme === 'cyberpunk');

  const metaTheme = document.querySelector('meta[name="theme-color"]');
  if (metaTheme) {
    const themeColors = {
      dark: '#08090c',
      light: '#f4f6fb',
      cyberpunk: '#070b18',
    };
    metaTheme.setAttribute('content', themeColors[nextTheme]);
  }

  if (persist) {
    localStorage.setItem(THEME_KEY, nextTheme);
  }
}

function populateModelOptions(provider, selectedModel) {
  const modelSelect = document.getElementById('settings-model');
  if (!modelSelect) return;

  const models = getModelOptions(provider);
  modelSelect.innerHTML = models.map((model) => `<option value="${model}">${model}</option>`).join('');
  modelSelect.value = models.includes(selectedModel) ? selectedModel : models[0];
}

function applySettings(settings, persist = true) {
  const merged = {
    ...DEFAULT_SETTINGS,
    ...(settings || {}),
  };

  state.settings = merged;
  populateModelOptions(merged.provider, merged.model);

  const providerSelect = document.getElementById('settings-provider');
  const temperatureInput = document.getElementById('settings-temperature');
  const temperatureValue = document.getElementById('settings-temperature-value');
  const themeSelect = document.getElementById('settings-theme');

  if (providerSelect) providerSelect.value = merged.provider;
  if (temperatureInput) temperatureInput.value = String(merged.temperature);
  if (temperatureValue) temperatureValue.textContent = Number(merged.temperature).toFixed(2);
  if (themeSelect) themeSelect.value = merged.theme;

  updateProviderDisplay(merged.provider, merged.model);
  applyTheme(merged.theme, persist);

  if (persist) {
    localStorage.setItem(SETTINGS_KEY, JSON.stringify(merged));
  }
}

function syncSettingsForm() {
  applySettings(state.settings, false);
}

function showAuthScreen() {
  showSection('auth-screen', true);
  showSection('app', false);
}

function showMainScreen() {
  showSection('auth-screen', false);
  showSection('app', true);
}

function showBackdrop() {
  let backdrop = document.getElementById('sidebar-backdrop');
  if (!backdrop) {
    backdrop = document.createElement('div');
    backdrop.id = 'sidebar-backdrop';
    backdrop.className = 'sidebar-backdrop';
    const appContainer = document.getElementById('app');
    (appContainer || document.body).appendChild(backdrop);
    backdrop.offsetHeight;
    backdrop.classList.add('visible');
    backdrop.addEventListener('click', () => {
      const sidebar = document.getElementById('sidebar');
      if (sidebar) {
        sidebar.classList.add('collapsed');
      }
      hideBackdrop();
    });
    return;
  }
  backdrop.classList.add('visible');
}

function hideBackdrop() {
  const backdrop = document.getElementById('sidebar-backdrop');
  if (!backdrop) return;
  backdrop.classList.remove('visible');
  setTimeout(() => backdrop.remove(), 300);
}

function initSidebar() {
  const sidebar = document.getElementById('sidebar');
  const toggleBtn = document.getElementById('btn-toggle-sidebar');
  if (!sidebar || !toggleBtn) return;

  sidebar.addEventListener('click', (event) => event.stopPropagation());

  const mq = window.matchMedia('(max-width: 768px)');
  if (mq.matches) {
    sidebar.classList.add('collapsed');
  }

  toggleBtn.addEventListener('click', () => {
    const isCollapsed = sidebar.classList.toggle('collapsed');
    if (mq.matches) {
      if (!isCollapsed) {
        showBackdrop();
      } else {
        hideBackdrop();
      }
    }
  });

  const handleBreakpoint = (event) => {
    if (event.matches) {
      sidebar.classList.add('collapsed');
      hideBackdrop();
    } else {
      sidebar.classList.remove('collapsed');
      hideBackdrop();
    }
  };

  if (mq.addEventListener) {
    mq.addEventListener('change', handleBreakpoint);
  } else if (mq.addListener) {
    mq.addListener(handleBreakpoint);
  }
}

function initParticles() {
  const canvas = document.getElementById('bg-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const resize = () => {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
  };

  resize();
  const particles = Array.from({ length: 54 }, () => ({
    x: Math.random() * canvas.width,
    y: Math.random() * canvas.height,
    vx: (Math.random() - 0.5) * 0.35,
    vy: (Math.random() - 0.5) * 0.35,
    r: Math.random() * 1.4 + 0.4,
    alpha: Math.random() * 0.35 + 0.08,
    color: ['#ffb238', '#8f7bff', '#2ee6c5'][Math.floor(Math.random() * 3)],
  }));

  const draw = () => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    particles.forEach((particle) => {
      particle.x += particle.vx;
      particle.y += particle.vy;
      if (particle.x < 0) particle.x = canvas.width;
      if (particle.x > canvas.width) particle.x = 0;
      if (particle.y < 0) particle.y = canvas.height;
      if (particle.y > canvas.height) particle.y = 0;

      ctx.beginPath();
      ctx.arc(particle.x, particle.y, particle.r, 0, Math.PI * 2);
      ctx.fillStyle = particle.color;
      ctx.globalAlpha = particle.alpha;
      ctx.fill();
    });
    ctx.globalAlpha = 1;

    requestAnimationFrame(draw);
  };

  draw();
  window.addEventListener('resize', resize);
}

function initAuthTabs() {
  const loginTab = document.getElementById('auth-tab-login');
  const signupTab = document.getElementById('auth-tab-signup');
  const loginPane = document.getElementById('login-pane');
  const signupPane = document.getElementById('signup-pane');

  const activate = (pane) => {
    const loginActive = pane === 'login';
    loginTab?.classList.toggle('is-active', loginActive);
    signupTab?.classList.toggle('is-active', !loginActive);
    loginPane?.classList.toggle('is-active', loginActive);
    signupPane?.classList.toggle('is-active', !loginActive);
  };

  loginTab?.addEventListener('click', () => activate('login'));
  signupTab?.addEventListener('click', () => activate('signup'));
  activate('login');
}

function initSettingsModal() {
  const modal = document.getElementById('settings-modal');
  const openBtn = document.getElementById('btn-open-settings');
  const closeBtn = document.getElementById('btn-close-settings');
  const cancelBtn = document.getElementById('btn-cancel-settings');
  const form = document.getElementById('settings-form');
  const providerSelect = document.getElementById('settings-provider');
  const temperatureInput = document.getElementById('settings-temperature');
  const temperatureValue = document.getElementById('settings-temperature-value');

  const openModal = () => {
    syncSettingsForm();
    modal?.classList.add('is-open');
    modal?.setAttribute('aria-hidden', 'false');
  };

  const closeModal = () => {
    modal?.classList.remove('is-open');
    modal?.setAttribute('aria-hidden', 'true');
  };

  openBtn?.addEventListener('click', openModal);
  closeBtn?.addEventListener('click', closeModal);
  cancelBtn?.addEventListener('click', closeModal);

  modal?.addEventListener('click', (event) => {
    if (event.target === modal) closeModal();
  });

  providerSelect?.addEventListener('change', () => {
    populateModelOptions(providerSelect.value, document.getElementById('settings-model')?.value);
  });

  temperatureInput?.addEventListener('input', () => {
    if (temperatureValue) {
      temperatureValue.textContent = Number(temperatureInput.value).toFixed(2);
    }
  });

  form?.addEventListener('submit', async (event) => {
    event.preventDefault();

    const payload = {
      provider: document.getElementById('settings-provider')?.value || DEFAULT_SETTINGS.provider,
      model: document.getElementById('settings-model')?.value || DEFAULT_SETTINGS.model,
      temperature: Number(document.getElementById('settings-temperature')?.value || DEFAULT_SETTINGS.temperature),
      theme: document.getElementById('settings-theme')?.value || DEFAULT_SETTINGS.theme,
    };

    try {
      const response = await apiRequest('/user/settings', {
        method: 'POST',
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || 'Failed to save settings');
      }

      applySettings(payload);
      closeModal();
      showToast('success', 'Settings saved');
    } catch (error) {
      showToast('error', error.message);
    }
  });
}

async function handleLogin(event) {
  event.preventDefault();
  const username = document.getElementById('login-username')?.value.trim();
  const password = document.getElementById('login-password')?.value;

  try {
    const response = await apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || 'Login failed');
    }

    state.user = data.username;
    applySettings(data.settings || DEFAULT_SETTINGS);
    showMainScreen();
    bootstrapMainApp();
    showToast('success', 'Logged in successfully');
  } catch (error) {
    showToast('error', error.message);
  }
}

async function handleSignup(event) {
  event.preventDefault();
  const username = document.getElementById('signup-username')?.value.trim();
  const password = document.getElementById('signup-password')?.value;

  try {
    const response = await apiRequest('/auth/signup', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || 'Signup failed');
    }

    showToast('success', data.message || 'Account created');
    document.getElementById('auth-tab-login')?.click();
  } catch (error) {
    showToast('error', error.message);
  }
}

async function handleLogout() {
  try {
    const response = await apiRequest('/auth/logout', {
      method: 'POST',
      body: '{}',
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || 'Logout failed');
    }

    state.user = null;
    state.chatBootstrapped = false;
    showAuthScreen();
    showToast('success', data.message || 'Logged out');
  } catch (error) {
    showToast('error', error.message);
  }
}

async function checkHealth() {
  try {
    const response = await fetch(`${API_BASE}/health`);
    if (!response.ok) return;
    const data = await response.json();
    if (!state.settings.provider) {
      updateProviderDisplay(data.llm_provider, data.llm_model);
    }
  } catch (error) {
    console.warn('Health check failed:', error.message);
  }
}

async function loadAuthState() {
  try {
    const response = await apiRequest('/auth/me', { method: 'GET', headers: {} });
    const data = await response.json();

    if (response.ok && data.logged_in) {
      state.user = data.username;
      applySettings(data.settings || DEFAULT_SETTINGS);
      showMainScreen();
      return true;
    }
  } catch (error) {
    console.warn('Auth check failed:', error.message);
  }

  const savedSettingsRaw = localStorage.getItem(SETTINGS_KEY);
  if (savedSettingsRaw) {
    try {
      applySettings(JSON.parse(savedSettingsRaw), false);
    } catch (error) {
      localStorage.removeItem(SETTINGS_KEY);
      applySettings(DEFAULT_SETTINGS, false);
    }
  } else {
    applySettings(DEFAULT_SETTINGS, false);
  }

  showAuthScreen();
  return false;
}

function bootstrapMainApp() {
  if (state.chatBootstrapped) return;
  if (!state.sessionId) {
    state.sessionId = generateSessionId();
  }

  const sessionDisplay = document.getElementById('session-display');
  if (sessionDisplay) {
    sessionDisplay.textContent = state.sessionId.substring(0, 16) + '…';
  }

  const userDisplay = document.getElementById('active-username');
  if (userDisplay) {
    userDisplay.textContent = state.user || 'Guest';
  }

  initChat(state.sessionId);
  initUpload();
  state.chatBootstrapped = true;
}

export function showToast(type, message) {
  const container = document.getElementById('toast-container');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.textContent = message;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(20px)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

function initThemeToggle() {
  const toggleBtn = document.getElementById('btn-theme-toggle');
  if (!toggleBtn) return;

  const savedTheme = localStorage.getItem(THEME_KEY) || DEFAULT_SETTINGS.theme;
  applyTheme(savedTheme, false);

  toggleBtn.addEventListener('click', () => {
    const currentTheme = document.body.dataset.theme || DEFAULT_SETTINGS.theme;
    const nextTheme = currentTheme === 'light' ? 'dark' : 'light';
    applyTheme(nextTheme);
    state.settings.theme = nextTheme;
    localStorage.setItem(SETTINGS_KEY, JSON.stringify(state.settings));
  });
}

document.addEventListener('DOMContentLoaded', () => {
  state.sessionId = generateSessionId();

  initThemeToggle();
  initAuthTabs();
  initSettingsModal();

  document.getElementById('login-form')?.addEventListener('submit', handleLogin);
  document.getElementById('signup-form')?.addEventListener('submit', handleSignup);
  document.getElementById('btn-logout')?.addEventListener('click', handleLogout);

  const providerSelect = document.getElementById('settings-provider');
  providerSelect?.addEventListener('change', () => {
    populateModelOptions(providerSelect.value, document.getElementById('settings-model')?.value);
  });

  const temperatureInput = document.getElementById('settings-temperature');
  const temperatureValue = document.getElementById('settings-temperature-value');
  temperatureInput?.addEventListener('input', () => {
    if (temperatureValue) {
      temperatureValue.textContent = Number(temperatureInput.value).toFixed(2);
    }
  });

  loadAuthState().then((loggedIn) => {
    if (loggedIn) {
      bootstrapMainApp();
    }
    checkHealth();
  });

  console.log(
    '%c Claudex Agent ',
    'background: linear-gradient(135deg,#0072ff,#7f00ff); color: white; font-weight: bold; padding: 4px 8px; border-radius: 4px;'
  );
  console.log(`Session: ${state.sessionId}`);
});
