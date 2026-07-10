// // // /**
// // //  * chat.js – Chat interface logic: sending messages, rendering bubbles,
// // //  * typing indicators, trajectory display, and metrics updates.
// // //  */

// // // import { showToast } from './app.js';

// // // const API_BASE = '/api';

// // // // ── State ─────────────────────────────────────────────────────────────────────
// // // let sessionId = null;
// // // let isThinking = false;
// // // let messageCount = 0;
// // // let successCount = 0;
// // // let totalResponseTime = 0;

// // // // ── DOM References ────────────────────────────────────────────────────────────
// // // const chatMessages      = document.getElementById('chat-messages');
// // // const welcomeScreen     = document.getElementById('welcome-screen');
// // // const messageInput      = document.getElementById('message-input');
// // // const sendBtn           = document.getElementById('send-btn');
// // // const trajectoryList    = document.getElementById('trajectory-list');
// // // const routeBadge        = document.getElementById('route-badge');
// // // const statusDot         = document.querySelector('.status-dot');
// // // const statusText        = document.querySelector('.status-text');

// // // // Metric display elements
// // // const metricTime        = document.getElementById('metric-time');
// // // const metricSuccess     = document.getElementById('metric-success');
// // // const metricMessages    = document.getElementById('metric-messages');
// // // const metricRoute       = document.getElementById('metric-route');

// // // // ── Initialization ────────────────────────────────────────────────────────────
// // // export function initChat(sid) {
// // //   sessionId = sid;
// // //   document.getElementById('session-display').textContent = sid.substring(0, 16) + '…';

// // //   // Send on Enter (Shift+Enter for newline)
// // //   messageInput.addEventListener('keydown', (e) => {
// // //     if (e.key === 'Enter' && !e.shiftKey) {
// // //       e.preventDefault();
// // //       sendMessage();
// // //     }
// // //   });

// // //   // Auto-resize textarea
// // //   messageInput.addEventListener('input', () => {
// // //     messageInput.style.height = 'auto';
// // //     messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + 'px';
// // //   });

// // //   sendBtn.addEventListener('click', sendMessage);

// // //   // Welcome capability card clicks
// // //   document.querySelectorAll('.cap-card').forEach(card => {
// // //     card.addEventListener('click', () => {
// // //       const query = card.dataset.query;
// // //       if (query) {
// // //         messageInput.value = query;
// // //         messageInput.dispatchEvent(new Event('input'));
// // //         sendMessage();
// // //       }
// // //     });
// // //   });

// // //   // Clear session button
// // //   document.getElementById('btn-clear-session')?.addEventListener('click', clearSession);
// // // }

// // // // ── Send Message ──────────────────────────────────────────────────────────────
// // // export async function sendMessage() {
// // //   const query = messageInput.value.trim();
// // //   if (!query || isThinking) return;

// // //   hideWelcome();
// // //   appendUserMessage(query);
// // //   messageInput.value = '';
// // //   messageInput.style.height = 'auto';
// // //   setThinking(true);
// // //   clearTrajectory();

// // //   const t0 = performance.now();

// // //   try {
// // //     const res = await fetch(`${API_BASE}/chat`, {
// // //       method: 'POST',
// // //       headers: { 'Content-Type': 'application/json' },
// // //       body: JSON.stringify({ query, session_id: sessionId }),
// // //     });

// // //     const data = await res.json();
// // //     const elapsed = performance.now() - t0;

// // //     if (!res.ok) {
// // //       throw new Error(data.error || `Server error ${res.status}`);
// // //     }

// // //     appendAssistantMessage(data);
// // //     updateTrajectory(data.trajectory || []);
// // //     updateMetrics(data.metrics || {}, elapsed, data.route);
// // //     updateRouteBadge(data.route, data.tool_name);
// // //     setThinking(false);
// // //     messageCount++;

// // //     if (data.metrics?.success !== false) successCount++;
// // //     totalResponseTime += elapsed;

// // //   } catch (err) {
// // //     setThinking(false);
// // //     appendErrorMessage(err.message);
// // //     showToast('error', '❌ ' + err.message);
// // //   }
// // // }

// // // // ── Message Rendering ─────────────────────────────────────────────────────────
// // // function appendUserMessage(text) {
// // //   const div = document.createElement('div');
// // //   div.className = 'message user';
// // //   div.innerHTML = `
// // //     <div class="message-avatar">👤</div>
// // //     <div class="message-bubble">
// // //       <div class="message-content">${escapeHtml(text)}</div>
// // //       <div class="message-meta">${formatTime(new Date())}</div>
// // //     </div>
// // //   `;
// // //   chatMessages.appendChild(div);
// // //   scrollToBottom();
// // // }

// // // function appendAssistantMessage(data) {
// // //   const { response, route, tool_name, metrics, plan } = data;
// // //   const toolBadgeHtml = tool_name
// // //     ? `<span class="tool-badge ${route}">🔧 ${tool_name}</span>`
// // //     : '';

// // //   const div = document.createElement('div');
// // //   div.className = 'message assistant';
// // //   div.innerHTML = `
// // //     <div class="message-avatar">🤖</div>
// // //     <div class="message-bubble">
// // //       <div class="message-content">${renderMarkdown(response)}</div>
// // //       <div class="message-meta">
// // //         ${formatTime(new Date())}
// // //         ${toolBadgeHtml}
// // //         ${metrics?.total_time_ms ? `<span>⚡ ${Math.round(metrics.total_time_ms)}ms</span>` : ''}
// // //         ${metrics?.quality_score ? `<span>✨ ${metrics.quality_score}%</span>` : ''}
// // //       </div>
// // //     </div>
// // //   `;
// // //   chatMessages.appendChild(div);
// // //   scrollToBottom();
// // // }

// // // function appendErrorMessage(errorText) {
// // //   const div = document.createElement('div');
// // //   div.className = 'message assistant';
// // //   div.innerHTML = `
// // //     <div class="message-avatar">⚠️</div>
// // //     <div class="message-bubble">
// // //       <div class="message-content">
// // //         <strong>Something went wrong:</strong><br>${escapeHtml(errorText)}
// // //         <br><br>Please check your <code>.env</code> file and ensure your API key is set.
// // //       </div>
// // //       <div class="message-meta">${formatTime(new Date())}</div>
// // //     </div>
// // //   `;
// // //   chatMessages.appendChild(div);
// // //   scrollToBottom();
// // // }

// // // // ── Trajectory Panel ──────────────────────────────────────────────────────────
// // // function clearTrajectory() {
// // //   trajectoryList.innerHTML = `<div class="trajectory-empty">⏳ Executing pipeline…</div>`;
// // // }

// // // export function updateTrajectory(steps) {
// // //   trajectoryList.innerHTML = '';
// // //   if (!steps || steps.length === 0) {
// // //     trajectoryList.innerHTML = `<div class="trajectory-empty">No trajectory data</div>`;
// // //     return;
// // //   }

// // //   steps.forEach((step, i) => {
// // //     const el = document.createElement('div');
// // //     el.className = 'trajectory-step';
// // //     el.style.animationDelay = `${i * 50}ms`;

// // //     const statusEmoji = {
// // //       success: '✅',
// // //       error:   '❌',
// // //       warning: '⚠️',
// // //       running: '🔄',
// // //     }[step.status] || '⚙️';

// // //     const nodeName = step.node.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());

// // //     el.innerHTML = `
// // //       <div class="step-icon ${step.status}">${statusEmoji}</div>
// // //       <div class="step-info">
// // //         <div class="step-name">${nodeName}</div>
// // //         <div class="step-detail">${escapeHtml(step.detail || '')}</div>
// // //       </div>
// // //       <div class="step-time">${step.duration_ms ? step.duration_ms.toFixed(0) + 'ms' : ''}</div>
// // //     `;
// // //     trajectoryList.appendChild(el);
// // //   });
// // // }

// // // // ── Metrics ───────────────────────────────────────────────────────────────────
// // // function updateMetrics(metrics, elapsedMs, route) {
// // //   if (metricTime)    metricTime.textContent    = Math.round(elapsedMs) + 'ms';
// // //   if (metricSuccess) metricSuccess.textContent = messageCount > 0
// // //     ? Math.round((successCount / messageCount) * 100) + '%'
// // //     : '—';
// // //   if (metricMessages) metricMessages.textContent = messageCount + 1;
// // //   if (metricRoute)    metricRoute.textContent    = route || '—';
// // // }

// // // // ── Route Badge ───────────────────────────────────────────────────────────────
// // // const ROUTE_ICONS = {
// // //   calculator: '🧮',
// // //   weather:    '🌤️',
// // //   search:     '🔍',
// // //   keyword:    '🔑',
// // //   rag:        '📄',
// // //   general:    '💬',
// // // };

// // // function updateRouteBadge(route, toolName) {
// // //   if (!routeBadge) return;
// // //   const icon = ROUTE_ICONS[route] || '⚙️';
// // //   const label = toolName || route || 'general';
// // //   routeBadge.className = `route-badge ${route} visible`;
// // //   routeBadge.innerHTML = `${icon} ${label}`;
// // // }

// // // // ── Typing Indicator ──────────────────────────────────────────────────────────
// // // let typingEl = null;

// // // function setThinking(active) {
// // //   isThinking = active;
// // //   sendBtn.disabled = active;
// // //   statusDot.className = `status-dot ${active ? 'thinking' : ''}`;
// // //   statusText.textContent = active ? 'Thinking…' : 'Ready';

// // //   if (active) {
// // //     if (!typingEl) {
// // //       const wrapper = document.createElement('div');
// // //       wrapper.className = 'message assistant';
// // //       wrapper.id = 'typing-wrapper';
// // //       wrapper.innerHTML = `
// // //         <div class="message-avatar">🤖</div>
// // //         <div class="typing-indicator">
// // //           <div class="typing-dot"></div>
// // //           <div class="typing-dot"></div>
// // //           <div class="typing-dot"></div>
// // //         </div>
// // //       `;
// // //       chatMessages.appendChild(wrapper);
// // //       typingEl = wrapper;
// // //       scrollToBottom();
// // //     }
// // //   } else {
// // //     const existing = document.getElementById('typing-wrapper');
// // //     if (existing) existing.remove();
// // //     typingEl = null;
// // //   }
// // // }

// // // // ── Session Management ────────────────────────────────────────────────────────
// // // async function clearSession() {
// // //   try {
// // //     await fetch(`${API_BASE}/clear`, {
// // //       method: 'POST',
// // //       headers: { 'Content-Type': 'application/json' },
// // //       body: JSON.stringify({ session_id: sessionId }),
// // //     });
// // //     chatMessages.innerHTML = '';
// // //     showWelcome();
// // //     clearTrajectory();
// // //     trajectoryList.innerHTML = `<div class="trajectory-empty">Send a message to see the agent's execution path</div>`;
// // //     if (routeBadge) routeBadge.className = 'route-badge';
// // //     messageCount = 0; successCount = 0;
// // //     showToast('success', '🗑️ Session cleared');
// // //   } catch (err) {
// // //     showToast('error', 'Failed to clear session');
// // //   }
// // // }

// // // // ── UI Helpers ────────────────────────────────────────────────────────────────
// // // function hideWelcome() {
// // //   const ws = document.getElementById('welcome-screen');
// // //   if (ws) ws.style.display = 'none';
// // // }

// // // function showWelcome() {
// // //   const ws = document.getElementById('welcome-screen');
// // //   if (ws) ws.style.display = 'flex';
// // // }

// // // function scrollToBottom() {
// // //   requestAnimationFrame(() => {
// // //     chatMessages.scrollTop = chatMessages.scrollHeight;
// // //   });
// // // }

// // // function formatTime(date) {
// // //   return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
// // // }

// // // function escapeHtml(text) {
// // //   const div = document.createElement('div');
// // //   div.textContent = text;
// // //   return div.innerHTML;
// // // }

// // // function renderMarkdown(text) {
// // //   // Use marked.js if available (loaded via CDN in HTML)
// // //   if (window.marked) {
// // //     try {
// // //       return window.marked.parse(text, { breaks: true, gfm: true });
// // //     } catch (e) {}
// // //   }
// // //   // Fallback: basic markdown
// // //   return text
// // //     .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
// // //     .replace(/\*(.*?)\*/g, '<em>$1</em>')
// // //     .replace(/`(.*?)`/g, '<code>$1</code>')
// // //     .replace(/\n/g, '<br>');
// // // }
// // /**
// //  * chat.js – Chat interface logic: sending messages, rendering bubbles,
// //  * typing indicators, trajectory display, and metrics updates.
// //  */

// // import { showToast } from './app.js';

// // const API_BASE = '/api';

// // // ── State ─────────────────────────────────────────────────────────────────────
// // let sessionId = null;
// // let isThinking = false;
// // let messageCount = 0;
// // let successCount = 0;
// // let totalResponseTime = 0;

// // // ── DOM References ────────────────────────────────────────────────────────────
// // const chatMessages      = document.getElementById('chat-messages');
// // const welcomeScreen     = document.getElementById('welcome-screen');
// // const messageInput      = document.getElementById('message-input');
// // const sendBtn           = document.getElementById('send-btn');
// // const trajectoryList    = document.getElementById('trajectory-list');
// // const routeBadge        = document.getElementById('route-badge');
// // const statusDot         = document.querySelector('.status-dot');
// // const statusText        = document.querySelector('.status-text');

// // // Metric display elements
// // const metricTime        = document.getElementById('metric-time');
// // const metricSuccess     = document.getElementById('metric-success');
// // const metricMessages    = document.getElementById('metric-messages');
// // const metricRoute       = document.getElementById('metric-route');

// // // ── Initialization ────────────────────────────────────────────────────────────
// // export function initChat(sid) {
// //   sessionId = sid;
// //   document.getElementById('session-display').textContent = sid.substring(0, 16) + '…';

// //   // Send on Enter (Shift+Enter for newline)
// //   messageInput.addEventListener('keydown', (e) => {
// //     if (e.key === 'Enter' && !e.shiftKey) {
// //       e.preventDefault();
// //       sendMessage();
// //     }
// //   });

// //   // Auto-resize textarea
// //   messageInput.addEventListener('input', () => {
// //     messageInput.style.height = 'auto';
// //     messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + 'px';
// //   });

// //   sendBtn.addEventListener('click', sendMessage);

// //   // Welcome capability card clicks
// //   document.querySelectorAll('.cap-card').forEach(card => {
// //     card.addEventListener('click', () => {
// //       const query = card.dataset.query;
// //       if (query) {
// //         messageInput.value = query;
// //         messageInput.dispatchEvent(new Event('input'));
// //         sendMessage();
// //       }
// //     });
// //   });

// //   // Clear session button
// //   document.getElementById('btn-clear-session')?.addEventListener('click', clearSession);
// // }

// // // ── Send Message ──────────────────────────────────────────────────────────────
// // export async function sendMessage() {
// //   const query = messageInput.value.trim();
// //   if (!query || isThinking) return;

// //   hideWelcome();
// //   appendUserMessage(query);
// //   messageInput.value = '';
// //   messageInput.style.height = 'auto';
// //   setThinking(true);
// //   clearTrajectory();

// //   const t0 = performance.now();

// //   try {
// //     const res = await fetch(`${API_BASE}/chat`, {
// //       method: 'POST',
// //       headers: { 'Content-Type': 'application/json' },
// //       body: JSON.stringify({ query, session_id: sessionId }),
// //     });

// //     const data = await res.json();
// //     const elapsed = performance.now() - t0;

// //     if (!res.ok) {
// //       throw new Error(data.error || `Server error ${res.status}`);
// //     }

// //     appendAssistantMessage(data);
// //     updateTrajectory(data.trajectory || []);
// //     updateMetrics(data.metrics || {}, elapsed, data.route);
// //     updateRouteBadge(data.route, data.tool_name);
// //     setThinking(false);
// //     messageCount++;

// //     if (data.metrics?.success !== false) successCount++;
// //     totalResponseTime += elapsed;

// //   } catch (err) {
// //     setThinking(false);
// //     appendErrorMessage(err.message);
// //     showToast('error', '❌ ' + err.message);
// //   }
// // }

// // // ── Message Rendering ─────────────────────────────────────────────────────────
// // function appendUserMessage(text) {
// //   const div = document.createElement('div');
// //   div.className = 'message user';
// //   div.innerHTML = `
// //     <div class="message-avatar">👤</div>
// //     <div class="message-bubble">
// //       <div class="message-content">${escapeHtml(text)}</div>
// //       <div class="message-meta">${formatTime(new Date())}</div>
// //     </div>
// //   `;
// //   chatMessages.appendChild(div);
// //   scrollToBottom();
// // }

// // function appendAssistantMessage(data) {
// //   const { response, route, tool_name, metrics, plan } = data;
// //   const toolBadgeHtml = tool_name
// //     ? `<span class="tool-badge ${route}">🔧 ${tool_name}</span>`
// //     : '';

// //   const div = document.createElement('div');
// //   div.className = 'message assistant';
// //   div.innerHTML = `
// //     <div class="message-avatar">🤖</div>
// //     <div class="message-bubble">
// //       <div class="message-content">${renderMarkdown(response)}</div>
// //       <div class="message-meta">
// //         ${formatTime(new Date())}
// //         ${toolBadgeHtml}
// //         ${metrics?.total_time_ms ? `<span>⚡ ${Math.round(metrics.total_time_ms)}ms</span>` : ''}
// //         ${metrics?.quality_score ? `<span>✨ ${metrics.quality_score}%</span>` : ''}
// //       </div>
// //     </div>
// //   `;
// //   chatMessages.appendChild(div);
// //   scrollToBottom();
// // }

// // function appendErrorMessage(errorText) {
// //   const div = document.createElement('div');
// //   div.className = 'message assistant';
// //   div.innerHTML = `
// //     <div class="message-avatar">⚠️</div>
// //     <div class="message-bubble">
// //       <div class="message-content">
// //         <strong>Something went wrong:</strong><br>${escapeHtml(errorText)}
// //         <br><br>Please check your <code>.env</code> file and ensure your API key is set.
// //       </div>
// //       <div class="message-meta">${formatTime(new Date())}</div>
// //     </div>
// //   `;
// //   chatMessages.appendChild(div);
// //   scrollToBottom();
// // }

// // // ── Trajectory Panel ──────────────────────────────────────────────────────────
// // function clearTrajectory() {
// //   trajectoryList.innerHTML = `<div class="trajectory-empty">⏳ Executing pipeline…</div>`;
// // }

// // export function updateTrajectory(steps) {
// //   trajectoryList.innerHTML = '';
// //   if (!steps || steps.length === 0) {
// //     trajectoryList.innerHTML = `<div class="trajectory-empty">No trajectory data</div>`;
// //     return;
// //   }

// //   steps.forEach((step, i) => {
// //     const el = document.createElement('div');
// //     el.className = 'trajectory-step';
// //     el.style.animationDelay = `${i * 50}ms`;

// //     const statusEmoji = {
// //       success: '✅',
// //       error:   '❌',
// //       warning: '⚠️',
// //       running: '🔄',
// //     }[step.status] || '⚙️';

// //     const nodeName = step.node.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());

// //     el.innerHTML = `
// //       <div class="step-icon ${step.status}">${statusEmoji}</div>
// //       <div class="step-info">
// //         <div class="step-name">${nodeName}</div>
// //         <div class="step-detail">${escapeHtml(step.detail || '')}</div>
// //       </div>
// //       <div class="step-time">${step.duration_ms ? step.duration_ms.toFixed(0) + 'ms' : ''}</div>
// //     `;
// //     trajectoryList.appendChild(el);
// //   });
// // }

// // // ── Metrics ───────────────────────────────────────────────────────────────────
// // function updateMetrics(metrics, elapsedMs, route) {
// //   if (metricTime)    metricTime.textContent    = Math.round(elapsedMs) + 'ms';
// //   if (metricSuccess) metricSuccess.textContent = messageCount > 0
// //     ? Math.round((successCount / messageCount) * 100) + '%'
// //     : '—';
// //   if (metricMessages) metricMessages.textContent = messageCount + 1;
// //   if (metricRoute)    metricRoute.textContent    = route || '—';
// // }

// // // ── Route Badge ───────────────────────────────────────────────────────────────
// // const ROUTE_ICONS = {
// //   calculator: '🧮',
// //   weather:    '🌤️',
// //   search:     '🔍',
// //   keyword:    '🔑',
// //   rag:        '📄',
// //   general:    '💬',
// // };

// // function updateRouteBadge(route, toolName) {
// //   if (!routeBadge) return;
// //   const icon = ROUTE_ICONS[route] || '⚙️';
// //   const label = toolName || route || 'general';
// //   routeBadge.className = `route-badge ${route} visible`;
// //   routeBadge.innerHTML = `${icon} ${label}`;
// // }

// // // ── Typing Indicator ──────────────────────────────────────────────────────────
// // let typingEl = null;

// // function setThinking(active) {
// //   isThinking = active;
// //   sendBtn.disabled = active;
// //   statusDot.className = `status-dot ${active ? 'thinking' : ''}`;
// //   statusText.textContent = active ? 'Thinking…' : 'Ready';

// //   if (active) {
// //     if (!typingEl) {
// //       const wrapper = document.createElement('div');
// //       wrapper.className = 'message assistant';
// //       wrapper.id = 'typing-wrapper';
// //       wrapper.innerHTML = `
// //         <div class="message-avatar">🤖</div>
// //         <div class="typing-indicator">
// //           <div class="typing-dot"></div>
// //           <div class="typing-dot"></div>
// //           <div class="typing-dot"></div>
// //         </div>
// //       `;
// //       chatMessages.appendChild(wrapper);
// //       typingEl = wrapper;
// //       scrollToBottom();
// //     }
// //   } else {
// //     const existing = document.getElementById('typing-wrapper');
// //     if (existing) existing.remove();
// //     typingEl = null;
// //   }
// // }

// // // ── Session Management ────────────────────────────────────────────────────────
// // async function clearSession() {
// //   try {
// //     await fetch(`${API_BASE}/clear`, {
// //       method: 'POST',
// //       headers: { 'Content-Type': 'application/json' },
// //       body: JSON.stringify({ session_id: sessionId }),
// //     });
// //     chatMessages.innerHTML = '';
// //     showWelcome();
// //     clearTrajectory();
// //     trajectoryList.innerHTML = `<div class="trajectory-empty">Send a message to see the agent's execution path</div>`;
// //     if (routeBadge) routeBadge.className = 'route-badge';
// //     messageCount = 0; successCount = 0;
// //     showToast('success', '🗑️ Session cleared');
// //   } catch (err) {
// //     showToast('error', 'Failed to clear session');
// //   }
// // }

// // // ── UI Helpers ────────────────────────────────────────────────────────────────
// // function hideWelcome() {
// //   const ws = document.getElementById('welcome-screen');
// //   if (ws) ws.style.display = 'none';
// // }

// // function showWelcome() {
// //   const ws = document.getElementById('welcome-screen');
// //   if (ws) ws.style.display = 'flex';
// // }

// // function scrollToBottom() {
// //   requestAnimationFrame(() => {
// //     chatMessages.scrollTop = chatMessages.scrollHeight;
// //   });
// // }

// // function formatTime(date) {
// //   return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
// // }

// // function escapeHtml(text) {
// //   const div = document.createElement('div');
// //   div.textContent = text;
// //   return div.innerHTML;
// // }

// // function renderMarkdown(text) {
// //   // Use marked.js if available (loaded via CDN in HTML)
// //   if (window.marked) {
// //     try {
// //       return window.marked.parse(text, { breaks: true, gfm: true });
// //     } catch (e) {}
// //   }
// //   // Fallback: basic markdown
// //   return text
// //     .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
// //     .replace(/\*(.*?)\*/g, '<em>$1</em>')
// //     .replace(/`(.*?)`/g, '<code>$1</code>')
// //     .replace(/\n/g, '<br>');
// // }
// /**
//  * chat.js – Chat interface logic: sending messages, rendering bubbles,
//  * typing indicators, trajectory display, and metrics updates.
//  */

// import { showToast } from './app.js';

// const API_BASE = '/api';

// // ── State ─────────────────────────────────────────────────────────────────────
// let sessionId = null;
// let isThinking = false;
// let messageCount = 0;
// let successCount = 0;
// let totalResponseTime = 0;

// // ── DOM References ────────────────────────────────────────────────────────────
// const chatMessages      = document.getElementById('chat-messages');
// const welcomeScreen     = document.getElementById('welcome-screen');
// const messageInput      = document.getElementById('message-input');
// const sendBtn           = document.getElementById('send-btn');
// const trajectoryList    = document.getElementById('trajectory-list');
// const routeBadge        = document.getElementById('route-badge');
// const statusDot         = document.querySelector('.status-dot');
// const statusText        = document.querySelector('.status-text');

// // Metric display elements
// const metricTime        = document.getElementById('metric-time');
// const metricSuccess     = document.getElementById('metric-success');
// const metricMessages    = document.getElementById('metric-messages');
// const metricRoute       = document.getElementById('metric-route');

// // ── Initialization ────────────────────────────────────────────────────────────
// export function initChat(sid) {
//   sessionId = sid;
//   document.getElementById('session-display').textContent = sid.substring(0, 16) + '…';

//   // Send on Enter (Shift+Enter for newline)
//   messageInput.addEventListener('keydown', (e) => {
//     if (e.key === 'Enter' && !e.shiftKey) {
//       e.preventDefault();
//       sendMessage();
//     }
//   });

//   // Auto-resize textarea
//   messageInput.addEventListener('input', () => {
//     messageInput.style.height = 'auto';
//     messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + 'px';
//   });

//   sendBtn.addEventListener('click', sendMessage);

//   // Welcome capability card clicks
//   document.querySelectorAll('.cap-card').forEach(card => {
//     card.addEventListener('click', () => {
//       const query = card.dataset.query;
//       if (query) {
//         messageInput.value = query;
//         messageInput.dispatchEvent(new Event('input'));
//         sendMessage();
//       }
//     });
//   });

//   // Clear session button
//   document.getElementById('btn-clear-session')?.addEventListener('click', clearSession);
// }

// // ── Send Message ──────────────────────────────────────────────────────────────
// export async function sendMessage() {
//   const query = messageInput.value.trim();
//   if (!query || isThinking) return;

//   hideWelcome();
//   appendUserMessage(query);
//   messageInput.value = '';
//   messageInput.style.height = 'auto';
//   setThinking(true);
//   clearTrajectory();

//   const t0 = performance.now();

//   try {
//     const res = await fetch(`${API_BASE}/chat`, {
//       method: 'POST',
//       headers: { 'Content-Type': 'application/json' },
//       body: JSON.stringify({ query, session_id: sessionId }),
//     });

//     const data = await res.json();
//     const elapsed = performance.now() - t0;

//     if (!res.ok) {
//       throw new Error(data.error || `Server error ${res.status}`);
//     }

//     appendAssistantMessage(data);
//     updateTrajectory(data.trajectory || []);
//     updateMetrics(data.metrics || {}, elapsed, data.route);
//     updateRouteBadge(data.route, data.tool_name);
//     setThinking(false);
//     messageCount++;

//     if (data.metrics?.success !== false) successCount++;
//     totalResponseTime += elapsed;

//   } catch (err) {
//     setThinking(false);
//     appendErrorMessage(err.message);
//     showToast('error', '❌ ' + err.message);
//   }
// }

// // ── Message Rendering ─────────────────────────────────────────────────────────
// function appendUserMessage(text) {
//   const div = document.createElement('div');
//   div.className = 'message user';
//   div.innerHTML = `
//     <div class="message-avatar">👤</div>
//     <div class="message-bubble">
//       <div class="message-content">${escapeHtml(text)}</div>
//       <div class="message-meta">${formatTime(new Date())}</div>
//     </div>
//   `;
//   chatMessages.appendChild(div);
//   scrollToBottom();
// }

// function appendAssistantMessage(data) {
//   const { response, route, tool_name, metrics, plan } = data;
//   const toolBadgeHtml = tool_name
//     ? `<span class="tool-badge ${route}">🔧 ${tool_name}</span>`
//     : '';

//   const div = document.createElement('div');
//   div.className = 'message assistant';
//   div.innerHTML = `
//     <div class="message-avatar">🤖</div>
//     <div class="message-bubble">
//       <div class="message-content">${renderMarkdown(response)}</div>
//       <div class="message-meta">
//         ${formatTime(new Date())}
//         ${toolBadgeHtml}
//         ${metrics?.total_time_ms ? `<span>⚡ ${Math.round(metrics.total_time_ms)}ms</span>` : ''}
//         ${metrics?.quality_score ? `<span>✨ ${metrics.quality_score}%</span>` : ''}
//       </div>
//     </div>
//   `;
//   chatMessages.appendChild(div);
//   scrollToBottom();
// }

// function appendErrorMessage(errorText) {
//   const div = document.createElement('div');
//   div.className = 'message assistant';
//   div.innerHTML = `
//     <div class="message-avatar">⚠️</div>
//     <div class="message-bubble">
//       <div class="message-content">
//         <strong>Something went wrong:</strong><br>${escapeHtml(errorText)}
//         <br><br>Please check your <code>.env</code> file and ensure your API key is set.
//       </div>
//       <div class="message-meta">${formatTime(new Date())}</div>
//     </div>
//   `;
//   chatMessages.appendChild(div);
//   scrollToBottom();
// }

// // ── Trajectory Panel ──────────────────────────────────────────────────────────
// function clearTrajectory() {
//   trajectoryList.innerHTML = `<div class="trajectory-empty">⏳ Executing pipeline…</div>`;
// }

// export function updateTrajectory(steps) {
//   trajectoryList.innerHTML = '';
//   if (!steps || steps.length === 0) {
//     trajectoryList.innerHTML = `<div class="trajectory-empty">No trajectory data</div>`;
//     return;
//   }

//   steps.forEach((step, i) => {
//     const el = document.createElement('div');
//     el.className = 'trajectory-step';
//     el.style.animationDelay = `${i * 50}ms`;

//     const statusEmoji = {
//       success: '✅',
//       error:   '❌',
//       warning: '⚠️',
//       running: '🔄',
//     }[step.status] || '⚙️';

//     const nodeName = step.node.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());

//     el.innerHTML = `
//       <div class="step-icon ${step.status}">${statusEmoji}</div>
//       <div class="step-info">
//         <div class="step-name">${nodeName}</div>
//         <div class="step-detail">${escapeHtml(step.detail || '')}</div>
//       </div>
//       <div class="step-time">${step.duration_ms ? step.duration_ms.toFixed(0) + 'ms' : ''}</div>
//     `;
//     trajectoryList.appendChild(el);
//   });
// }

// // ── Metrics ───────────────────────────────────────────────────────────────────
// function updateMetrics(metrics, elapsedMs, route) {
//   if (metricTime)    metricTime.textContent    = Math.round(elapsedMs) + 'ms';
//   if (metricSuccess) metricSuccess.textContent = messageCount > 0
//     ? Math.round((successCount / messageCount) * 100) + '%'
//     : '—';
//   if (metricMessages) metricMessages.textContent = messageCount + 1;
//   if (metricRoute)    metricRoute.textContent    = route || '—';
// }

// // ── Route Badge ───────────────────────────────────────────────────────────────
// const ROUTE_ICONS = {
//   calculator: '🧮',
//   weather:    '🌤️',
//   search:     '🔍',
//   keyword:    '🔑',
//   rag:        '📄',
//   general:    '💬',
// };

// function updateRouteBadge(route, toolName) {
//   if (!routeBadge) return;
//   const icon = ROUTE_ICONS[route] || '⚙️';
//   const label = toolName || route || 'general';
//   routeBadge.className = `route-badge ${route} visible`;
//   routeBadge.innerHTML = `${icon} ${label}`;
// }

// // ── Typing Indicator ──────────────────────────────────────────────────────────
// let typingEl = null;

// function setThinking(active) {
//   isThinking = active;
//   sendBtn.disabled = active;
//   statusDot.className = `status-dot ${active ? 'thinking' : ''}`;
//   statusText.textContent = active ? 'Thinking…' : 'Ready';

//   if (active) {
//     if (!typingEl) {
//       const wrapper = document.createElement('div');
//       wrapper.className = 'message assistant';
//       wrapper.id = 'typing-wrapper';
//       wrapper.innerHTML = `
//         <div class="message-avatar">🤖</div>
//         <div class="typing-indicator">
//           <div class="typing-dot"></div>
//           <div class="typing-dot"></div>
//           <div class="typing-dot"></div>
//         </div>
//       `;
//       chatMessages.appendChild(wrapper);
//       typingEl = wrapper;
//       scrollToBottom();
//     }
//   } else {
//     const existing = document.getElementById('typing-wrapper');
//     if (existing) existing.remove();
//     typingEl = null;
//   }
// }

// // ── Session Management ────────────────────────────────────────────────────────
// async function clearSession() {
//   try {
//     await fetch(`${API_BASE}/clear`, {
//       method: 'POST',
//       headers: { 'Content-Type': 'application/json' },
//       body: JSON.stringify({ session_id: sessionId }),
//     });
//     chatMessages.innerHTML = '';
//     showWelcome();
//     clearTrajectory();
//     trajectoryList.innerHTML = `<div class="trajectory-empty">Send a message to see the agent's execution path</div>`;
//     if (routeBadge) routeBadge.className = 'route-badge';
//     messageCount = 0; successCount = 0;
//     showToast('success', '🗑️ Session cleared');
//   } catch (err) {
//     showToast('error', 'Failed to clear session');
//   }
// }

// // ── UI Helpers ────────────────────────────────────────────────────────────────
// function hideWelcome() {
//   const ws = document.getElementById('welcome-screen');
//   if (ws) ws.style.display = 'none';
// }

// function showWelcome() {
//   const ws = document.getElementById('welcome-screen');
//   if (ws) ws.style.display = 'flex';
// }

// function scrollToBottom() {
//   requestAnimationFrame(() => {
//     chatMessages.scrollTop = chatMessages.scrollHeight;
//   });
// }

// function formatTime(date) {
//   return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
// }

// function escapeHtml(text) {
//   const div = document.createElement('div');
//   div.textContent = text;
//   return div.innerHTML;
// }

// function renderMarkdown(text) {
//   // Use marked.js if available (loaded via CDN in HTML)
//   if (window.marked) {
//     try {
//       return window.marked.parse(text, { breaks: true, gfm: true });
//     } catch (e) {}
//   }
//   // Fallback: basic markdown
//   return text
//     .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
//     .replace(/\*(.*?)\*/g, '<em>$1</em>')
//     .replace(/`(.*?)`/g, '<code>$1</code>')
//     .replace(/\n/g, '<br>');
// }
/**
 * chat.js – Chat interface logic: sending messages, rendering bubbles,
 * typing indicators, trajectory display, and metrics updates.
 */

import { showToast } from './app.js';

const API_BASE = '/api';

const CLAUDEX_LOGO_SVG = `
<svg viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" class="claudex-logo-inline">
  <path d="M50 15 L80 32 L80 68 L50 85 L20 68 L20 32 Z" stroke="url(#claudex-grad)" stroke-width="5" />
  <path d="M50 15 L50 35 L80 32 M80 68 L60 55 L50 85 M20 68 L40 55 L20 32 M50 35 L60 55 L40 55 Z" stroke="url(#claudex-grad)" stroke-width="4.5" />
  <circle cx="50" cy="15" r="4.5" fill="#00f2fe" stroke="none" />
  <circle cx="80" cy="32" r="4.5" fill="#00e1ff" stroke="none" />
  <circle cx="80" cy="68" r="4.5" fill="#00a2ff" stroke="none" />
  <circle cx="50" cy="85" r="4.5" fill="#0072ff" stroke="none" />
  <circle cx="20" cy="68" r="4.5" fill="#4b50ff" stroke="none" />
  <circle cx="20" cy="32" r="4.5" fill="#7f00ff" stroke="none" />
  <circle cx="50" cy="35" r="3.5" fill="#00d2ff" stroke="none" />
  <circle cx="60" cy="55" r="3.5" fill="#008cff" stroke="none" />
  <circle cx="40" cy="55" r="3.5" fill="#6633ff" stroke="none" />
</svg>
`;

// ── State ─────────────────────────────────────────────────────────────────────
let sessionId = null;
let isThinking = false;
let messageCount = 0;
let successCount = 0;
let totalResponseTime = 0;

// ── DOM References ────────────────────────────────────────────────────────────
const chatMessages      = document.getElementById('chat-messages');
const welcomeScreen     = document.getElementById('welcome-screen');
const messageInput      = document.getElementById('message-input');
const sendBtn           = document.getElementById('send-btn');
const trajectoryList    = document.getElementById('trajectory-list');
const routeBadge        = document.getElementById('route-badge');
const statusDot         = document.querySelector('.status-dot');
const statusText        = document.querySelector('.status-text');

// Metric display elements
const metricTime        = document.getElementById('metric-time');
const metricSuccess     = document.getElementById('metric-success');
const metricMessages    = document.getElementById('metric-messages');
const metricRoute       = document.getElementById('metric-route');

// ── Initialization ────────────────────────────────────────────────────────────
export function initChat(sid) {
  sessionId = sid;
  document.getElementById('session-display').textContent = sid.substring(0, 16) + '…';

  // Send on Enter (Shift+Enter for newline)
  messageInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  // Auto-resize textarea
  messageInput.addEventListener('input', () => {
    messageInput.style.height = 'auto';
    messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + 'px';
  });

  sendBtn.addEventListener('click', sendMessage);

  // Welcome capability card clicks
  document.querySelectorAll('.cap-card').forEach(card => {
    card.addEventListener('click', () => {
      const query = card.dataset.query;
      if (query) {
        messageInput.value = query;
        messageInput.dispatchEvent(new Event('input'));
        sendMessage();
      }
    });
  });

  // Clear session button
  document.getElementById('btn-clear-session')?.addEventListener('click', clearSession);
}

// ── Send Message ──────────────────────────────────────────────────────────────
export async function sendMessage() {
  const query = messageInput.value.trim();
  if (!query || isThinking) return;

  hideWelcome();
  appendUserMessage(query);
  messageInput.value = '';
  messageInput.style.height = 'auto';
  setThinking(true);
  clearTrajectory();

  const t0 = performance.now();

  try {
    const res = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, session_id: sessionId }),
    });

    const data = await res.json();
    const elapsed = performance.now() - t0;

    if (!res.ok) {
      throw new Error(data.error || `Server error ${res.status}`);
    }

    appendAssistantMessage(data);
    updateTrajectory(data.trajectory || []);
    updateMetrics(data.metrics || {}, elapsed, data.route);
    updateRouteBadge(data.route, data.tool_name);
    setThinking(false);
    messageCount++;

    if (data.metrics?.success !== false) successCount++;
    totalResponseTime += elapsed;

  } catch (err) {
    setThinking(false);
    appendErrorMessage(err.message);
    showToast('error', '❌ ' + err.message);
  }
}

// ── Message Rendering ─────────────────────────────────────────────────────────
function appendUserMessage(text) {
  const div = document.createElement('div');
  div.className = 'message user';
  div.innerHTML = `
    <div class="message-avatar">👤</div>
    <div class="message-bubble">
      <div class="message-content">${escapeHtml(text)}</div>
      <div class="message-meta">${formatTime(new Date())}</div>
    </div>
  `;
  chatMessages.appendChild(div);
  scrollToBottom();
}

function appendAssistantMessage(data) {
  const { response, route, tool_name, metrics, plan } = data;
  const toolBadgeHtml = tool_name
    ? `<span class="tool-badge ${route}">🔧 ${tool_name}</span>`
    : '';

  const div = document.createElement('div');
  div.className = 'message assistant';
  div.innerHTML = `
    <div class="message-avatar">${CLAUDEX_LOGO_SVG}</div>
    <div class="message-bubble">
      <div class="message-content">${renderMarkdown(response)}</div>
      <div class="message-meta">
        ${formatTime(new Date())}
        ${toolBadgeHtml}
        ${metrics?.total_time_ms ? `<span>⚡ ${Math.round(metrics.total_time_ms)}ms</span>` : ''}
        ${metrics?.quality_score ? `<span>✨ ${metrics.quality_score}%</span>` : ''}
      </div>
    </div>
  `;
  chatMessages.appendChild(div);
  scrollToBottom();
}

function appendErrorMessage(errorText) {
  const div = document.createElement('div');
  div.className = 'message assistant';
  div.innerHTML = `
    <div class="message-avatar">⚠️</div>
    <div class="message-bubble">
      <div class="message-content">
        <strong>Something went wrong:</strong><br>${escapeHtml(errorText)}
        <br><br>Please check your <code>.env</code> file and ensure your API key is set.
      </div>
      <div class="message-meta">${formatTime(new Date())}</div>
    </div>
  `;
  chatMessages.appendChild(div);
  scrollToBottom();
}

// ── Trajectory Panel ──────────────────────────────────────────────────────────
function clearTrajectory() {
  trajectoryList.innerHTML = `<div class="trajectory-empty">⏳ Executing pipeline…</div>`;
}

export function updateTrajectory(steps) {
  trajectoryList.innerHTML = '';
  if (!steps || steps.length === 0) {
    trajectoryList.innerHTML = `<div class="trajectory-empty">No trajectory data</div>`;
    return;
  }

  steps.forEach((step, i) => {
    const el = document.createElement('div');
    el.className = 'trajectory-step';
    el.style.animationDelay = `${i * 50}ms`;

    const statusEmoji = {
      success: '✅',
      error:   '❌',
      warning: '⚠️',
      running: '🔄',
    }[step.status] || '⚙️';

    const nodeName = step.node.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());

    el.innerHTML = `
      <div class="step-icon ${step.status}">${statusEmoji}</div>
      <div class="step-info">
        <div class="step-name">${nodeName}</div>
        <div class="step-detail">${escapeHtml(step.detail || '')}</div>
      </div>
      <div class="step-time">${step.duration_ms ? step.duration_ms.toFixed(0) + 'ms' : ''}</div>
    `;
    trajectoryList.appendChild(el);
  });
}

// ── Metrics ───────────────────────────────────────────────────────────────────
function updateMetrics(metrics, elapsedMs, route) {
  if (metricTime)    metricTime.textContent    = Math.round(elapsedMs) + 'ms';
  if (metricSuccess) metricSuccess.textContent = messageCount > 0
    ? Math.round((successCount / messageCount) * 100) + '%'
    : '—';
  if (metricMessages) metricMessages.textContent = messageCount + 1;
  if (metricRoute)    metricRoute.textContent    = route || '—';
}

// ── Route Badge ───────────────────────────────────────────────────────────────
const ROUTE_ICONS = {
  calculator: '🧮',
  weather:    '🌤️',
  search:     '🔍',
  keyword:    '🔑',
  rag:        '📄',
  general:    '💬',
};

function updateRouteBadge(route, toolName) {
  if (!routeBadge) return;
  const icon = ROUTE_ICONS[route] || '⚙️';
  const label = toolName || route || 'general';
  routeBadge.className = `route-badge ${route} visible`;
  routeBadge.innerHTML = `${icon} ${label}`;
}

// ── Typing Indicator ──────────────────────────────────────────────────────────
let typingEl = null;

function setThinking(active) {
  isThinking = active;
  sendBtn.disabled = active;
  statusDot.className = `status-dot ${active ? 'thinking' : ''}`;
  statusText.textContent = active ? 'Thinking…' : 'Ready';

  if (active) {
    if (!typingEl) {
      const wrapper = document.createElement('div');
      wrapper.className = 'message assistant';
      wrapper.id = 'typing-wrapper';
      wrapper.innerHTML = `
        <div class="message-avatar">${CLAUDEX_LOGO_SVG}</div>
        <div class="typing-indicator">
          <div class="typing-dot"></div>
          <div class="typing-dot"></div>
          <div class="typing-dot"></div>
        </div>
      `;
      chatMessages.appendChild(wrapper);
      typingEl = wrapper;
      scrollToBottom();
    }
  } else {
    const existing = document.getElementById('typing-wrapper');
    if (existing) existing.remove();
    typingEl = null;
  }
}

// ── Session Management ────────────────────────────────────────────────────────
async function clearSession() {
  try {
    await fetch(`${API_BASE}/clear`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: sessionId }),
    });
    chatMessages.innerHTML = '';
    showWelcome();
    clearTrajectory();
    trajectoryList.innerHTML = `<div class="trajectory-empty">Send a message to see the agent's execution path</div>`;
    if (routeBadge) routeBadge.className = 'route-badge';
    messageCount = 0; successCount = 0;
    showToast('success', '🗑️ Session cleared');
  } catch (err) {
    showToast('error', 'Failed to clear session');
  }
}

// ── UI Helpers ────────────────────────────────────────────────────────────────
function hideWelcome() {
  const ws = document.getElementById('welcome-screen');
  if (ws) ws.style.display = 'none';
}

function showWelcome() {
  const ws = document.getElementById('welcome-screen');
  if (ws) ws.style.display = 'flex';
}

function scrollToBottom() {
  requestAnimationFrame(() => {
    chatMessages.scrollTop = chatMessages.scrollHeight;
  });
}

function formatTime(date) {
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

function renderMarkdown(text) {
  // Use marked.js if available (loaded via CDN in HTML)
  if (window.marked) {
    try {
      return window.marked.parse(text, { breaks: true, gfm: true });
    } catch (e) {}
  }
  // Fallback: basic markdown
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`(.*?)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br>');
}