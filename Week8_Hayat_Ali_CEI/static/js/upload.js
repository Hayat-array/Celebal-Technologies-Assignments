// // // /**
// // //  * upload.js – Document upload handling for the RAG pipeline.
// // //  * Supports drag-and-drop and click-to-upload.
// // //  */

// // // import { showToast } from './app.js';

// // // const API_BASE = '/api';

// // // // ── DOM References ────────────────────────────────────────────────────────────
// // // const uploadZone     = document.getElementById('upload-zone');
// // // const uploadInput    = document.getElementById('upload-input');
// // // const uploadProgress = document.getElementById('upload-progress');
// // // const uploadBar      = document.getElementById('upload-bar');
// // // const docList        = document.getElementById('doc-list');
// // // const knowledgeStatus = document.getElementById('knowledge-status');

// // // const uploadedDocs = [];

// // // // ── Initialization ────────────────────────────────────────────────────────────
// // // export function initUpload() {
// // //   if (!uploadZone) return;

// // //   // Click to upload
// // //   uploadZone.addEventListener('click', () => uploadInput.click());

// // //   // File selected via file picker
// // //   uploadInput.addEventListener('change', (e) => {
// // //     if (e.target.files.length > 0) {
// // //       handleFiles(Array.from(e.target.files));
// // //       e.target.value = ''; // Reset so same file can be re-uploaded
// // //     }
// // //   });

// // //   // Drag and drop
// // //   uploadZone.addEventListener('dragover', (e) => {
// // //     e.preventDefault();
// // //     uploadZone.classList.add('drag-over');
// // //   });

// // //   uploadZone.addEventListener('dragleave', () => {
// // //     uploadZone.classList.remove('drag-over');
// // //   });

// // //   uploadZone.addEventListener('drop', (e) => {
// // //     e.preventDefault();
// // //     uploadZone.classList.remove('drag-over');
// // //     const files = Array.from(e.dataTransfer.files);
// // //     handleFiles(files);
// // //   });

// // //   // Reset knowledge base
// // //   document.getElementById('btn-reset-kb')?.addEventListener('click', resetKnowledge);

// // //   // Check if we already have docs (on page load)
// // //   checkKnowledgeBase();
// // // }

// // // // ── Handle File Upload ────────────────────────────────────────────────────────
// // // async function handleFiles(files) {
// // //   const allowed = ['application/pdf', 'text/plain', 'text/markdown'];
// // //   const allowedExts = ['.pdf', '.txt', '.md'];

// // //   for (const file of files) {
// // //     const ext = '.' + file.name.split('.').pop().toLowerCase();
// // //     if (!allowedExts.includes(ext)) {
// // //       showToast('error', `❌ ${file.name} — unsupported type. Use PDF, TXT, or MD`);
// // //       continue;
// // //     }
// // //     await uploadFile(file);
// // //   }
// // // }

// // // async function uploadFile(file) {
// // //   setUploading(true);
// // //   showToast('info', `📤 Uploading ${file.name}…`);

// // //   const formData = new FormData();
// // //   formData.append('file', file);

// // //   try {
// // //     const res = await fetch(`${API_BASE}/upload`, {
// // //       method: 'POST',
// // //       body: formData,
// // //     });
// // //     const data = await res.json();

// // //     setUploading(false);

// // //     if (!res.ok || !data.success) {
// // //       throw new Error(data.error || 'Upload failed');
// // //     }

// // //     addDocBadge(data.filename, data.chunks);
// // //     updateKnowledgeStatus(true);
// // //     showToast('success', `✅ ${data.filename} — ${data.chunks} chunks indexed`);

// // //   } catch (err) {
// // //     setUploading(false);
// // //     showToast('error', `❌ Upload failed: ${err.message}`);
// // //   }
// // // }

// // // // ── UI Updates ────────────────────────────────────────────────────────────────
// // // function setUploading(active) {
// // //   if (!uploadProgress) return;
// // //   if (active) {
// // //     uploadProgress.classList.add('active');
// // //     uploadBar.style.width = '0%';
// // //     // Animate progress bar (fake, since we don't have progress events)
// // //     let progress = 0;
// // //     const interval = setInterval(() => {
// // //       progress += Math.random() * 15;
// // //       if (progress >= 90) {
// // //         clearInterval(interval);
// // //         progress = 90;
// // //       }
// // //       uploadBar.style.width = progress + '%';
// // //     }, 200);
// // //     uploadProgress._interval = interval;
// // //   } else {
// // //     if (uploadProgress._interval) {
// // //       clearInterval(uploadProgress._interval);
// // //       uploadProgress._interval = null;
// // //     }
// // //     uploadBar.style.width = '100%';
// // //     setTimeout(() => {
// // //       uploadProgress.classList.remove('active');
// // //       uploadBar.style.width = '0%';
// // //     }, 500);
// // //   }
// // // }

// // // function addDocBadge(filename, chunks) {
// // //   if (!docList) return;
// // //   const badge = document.createElement('div');
// // //   badge.className = 'doc-badge';
// // //   badge.innerHTML = `
// // //     <span>📄</span>
// // //     <span style="flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${filename}</span>
// // //     <span style="opacity:0.6;font-size:10px">${chunks} chunks</span>
// // //   `;
// // //   docList.appendChild(badge);
// // //   uploadedDocs.push(filename);
// // // }

// // // function updateKnowledgeStatus(hasKnowledge) {
// // //   if (!knowledgeStatus) return;
// // //   knowledgeStatus.textContent = hasKnowledge ? '🟢 Documents loaded' : '⚪ No documents';
// // //   knowledgeStatus.style.color = hasKnowledge ? 'var(--accent-green)' : 'var(--text-muted)';
// // // }

// // // async function checkKnowledgeBase() {
// // //   try {
// // //     const res = await fetch(`${API_BASE}/health`);
// // //     const data = await res.json();
// // //     updateKnowledgeStatus(data.has_documents);
// // //   } catch (e) {
// // //     // Server not running yet, ignore
// // //   }
// // // }

// // // async function resetKnowledge() {
// // //   if (!confirm('Reset the knowledge base? All uploaded documents will be removed.')) return;
// // //   try {
// // //     const res = await fetch(`${API_BASE}/reset-knowledge`, { method: 'POST' });
// // //     const data = await res.json();
// // //     if (data.success) {
// // //       if (docList) docList.innerHTML = '';
// // //       uploadedDocs.length = 0;
// // //       updateKnowledgeStatus(false);
// // //       showToast('success', '🗑️ Knowledge base reset');
// // //     }
// // //   } catch (err) {
// // //     showToast('error', 'Failed to reset knowledge base');
// // //   }
// // // }
// // /**
// //  * upload.js – Document upload handling for the RAG pipeline.
// //  * Supports drag-and-drop and click-to-upload.
// //  */

// // import { showToast } from './app.js';

// // const API_BASE = '/api';

// // // ── DOM References ────────────────────────────────────────────────────────────
// // const uploadZone     = document.getElementById('upload-zone');
// // const uploadInput    = document.getElementById('upload-input');
// // const uploadProgress = document.getElementById('upload-progress');
// // const uploadBar      = document.getElementById('upload-bar');
// // const docList        = document.getElementById('doc-list');
// // const knowledgeStatus = document.getElementById('knowledge-status');

// // const uploadedDocs = [];

// // // ── Initialization ────────────────────────────────────────────────────────────
// // export function initUpload() {
// //   if (!uploadZone) return;

// //   // Click to upload
// //   uploadZone.addEventListener('click', () => uploadInput.click());

// //   // File selected via file picker
// //   uploadInput.addEventListener('change', (e) => {
// //     if (e.target.files.length > 0) {
// //       handleFiles(Array.from(e.target.files));
// //       e.target.value = ''; // Reset so same file can be re-uploaded
// //     }
// //   });

// //   // Drag and drop
// //   uploadZone.addEventListener('dragover', (e) => {
// //     e.preventDefault();
// //     uploadZone.classList.add('drag-over');
// //   });

// //   uploadZone.addEventListener('dragleave', () => {
// //     uploadZone.classList.remove('drag-over');
// //   });

// //   uploadZone.addEventListener('drop', (e) => {
// //     e.preventDefault();
// //     uploadZone.classList.remove('drag-over');
// //     const files = Array.from(e.dataTransfer.files);
// //     handleFiles(files);
// //   });

// //   // Reset knowledge base
// //   document.getElementById('btn-reset-kb')?.addEventListener('click', resetKnowledge);

// //   // Check if we already have docs (on page load)
// //   checkKnowledgeBase();
// // }

// // // ── Handle File Upload ────────────────────────────────────────────────────────
// // async function handleFiles(files) {
// //   const allowed = ['application/pdf', 'text/plain', 'text/markdown'];
// //   const allowedExts = ['.pdf', '.txt', '.md'];

// //   for (const file of files) {
// //     const ext = '.' + file.name.split('.').pop().toLowerCase();
// //     if (!allowedExts.includes(ext)) {
// //       showToast('error', `❌ ${file.name} — unsupported type. Use PDF, TXT, or MD`);
// //       continue;
// //     }
// //     await uploadFile(file);
// //   }
// // }

// // async function uploadFile(file) {
// //   setUploading(true);
// //   showToast('info', `📤 Uploading ${file.name}…`);

// //   const formData = new FormData();
// //   formData.append('file', file);

// //   try {
// //     const res = await fetch(`${API_BASE}/upload`, {
// //       method: 'POST',
// //       body: formData,
// //     });
// //     const data = await res.json();

// //     setUploading(false);

// //     if (!res.ok || !data.success) {
// //       throw new Error(data.error || 'Upload failed');
// //     }

// //     addDocBadge(data.filename, data.chunks);
// //     updateKnowledgeStatus(true);
// //     showToast('success', `✅ ${data.filename} — ${data.chunks} chunks indexed`);

// //   } catch (err) {
// //     setUploading(false);
// //     showToast('error', `❌ Upload failed: ${err.message}`);
// //   }
// // }

// // // ── UI Updates ────────────────────────────────────────────────────────────────
// // function setUploading(active) {
// //   if (!uploadProgress) return;
// //   if (active) {
// //     uploadProgress.classList.add('active');
// //     uploadBar.style.width = '0%';
// //     // Animate progress bar (fake, since we don't have progress events)
// //     let progress = 0;
// //     const interval = setInterval(() => {
// //       progress += Math.random() * 15;
// //       if (progress >= 90) {
// //         clearInterval(interval);
// //         progress = 90;
// //       }
// //       uploadBar.style.width = progress + '%';
// //     }, 200);
// //     uploadProgress._interval = interval;
// //   } else {
// //     if (uploadProgress._interval) {
// //       clearInterval(uploadProgress._interval);
// //       uploadProgress._interval = null;
// //     }
// //     uploadBar.style.width = '100%';
// //     setTimeout(() => {
// //       uploadProgress.classList.remove('active');
// //       uploadBar.style.width = '0%';
// //     }, 500);
// //   }
// // }

// // function addDocBadge(filename, chunks) {
// //   if (!docList) return;
// //   const badge = document.createElement('div');
// //   badge.className = 'doc-badge';
// //   badge.innerHTML = `
// //     <span>📄</span>
// //     <span style="flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${filename}</span>
// //     <span style="opacity:0.6;font-size:10px">${chunks} chunks</span>
// //   `;
// //   docList.appendChild(badge);
// //   uploadedDocs.push(filename);
// // }

// // function updateKnowledgeStatus(hasKnowledge) {
// //   if (!knowledgeStatus) return;
// //   knowledgeStatus.textContent = hasKnowledge ? '🟢 Documents loaded' : '⚪ No documents';
// //   knowledgeStatus.style.color = hasKnowledge ? 'var(--accent-green)' : 'var(--text-muted)';
// // }

// // async function checkKnowledgeBase() {
// //   try {
// //     const res = await fetch(`${API_BASE}/health`);
// //     const data = await res.json();
// //     updateKnowledgeStatus(data.has_documents);
// //   } catch (e) {
// //     // Server not running yet, ignore
// //   }
// // }

// // async function resetKnowledge() {
// //   if (!confirm('Reset the knowledge base? All uploaded documents will be removed.')) return;
// //   try {
// //     const res = await fetch(`${API_BASE}/reset-knowledge`, { method: 'POST' });
// //     const data = await res.json();
// //     if (data.success) {
// //       if (docList) docList.innerHTML = '';
// //       uploadedDocs.length = 0;
// //       updateKnowledgeStatus(false);
// //       showToast('success', '🗑️ Knowledge base reset');
// //     }
// //   } catch (err) {
// //     showToast('error', 'Failed to reset knowledge base');
// //   }
// // }
// /**
//  * upload.js – Document upload handling for the RAG pipeline.
//  * Supports drag-and-drop and click-to-upload.
//  */

// import { showToast } from './app.js';

// const API_BASE = '/api';

// // ── DOM References ────────────────────────────────────────────────────────────
// const uploadZone     = document.getElementById('upload-zone');
// const uploadInput    = document.getElementById('upload-input');
// const uploadProgress = document.getElementById('upload-progress');
// const uploadBar      = document.getElementById('upload-bar');
// const docList        = document.getElementById('doc-list');
// const knowledgeStatus = document.getElementById('knowledge-status');

// const uploadedDocs = [];

// // ── Initialization ────────────────────────────────────────────────────────────
// export function initUpload() {
//   if (!uploadZone) return;

//   // Click to upload
//   uploadZone.addEventListener('click', () => uploadInput.click());

//   // File selected via file picker
//   uploadInput.addEventListener('change', (e) => {
//     if (e.target.files.length > 0) {
//       handleFiles(Array.from(e.target.files));
//       e.target.value = ''; // Reset so same file can be re-uploaded
//     }
//   });

//   // Drag and drop
//   uploadZone.addEventListener('dragover', (e) => {
//     e.preventDefault();
//     uploadZone.classList.add('drag-over');
//   });

//   uploadZone.addEventListener('dragleave', () => {
//     uploadZone.classList.remove('drag-over');
//   });

//   uploadZone.addEventListener('drop', (e) => {
//     e.preventDefault();
//     uploadZone.classList.remove('drag-over');
//     const files = Array.from(e.dataTransfer.files);
//     handleFiles(files);
//   });

//   // Reset knowledge base
//   document.getElementById('btn-reset-kb')?.addEventListener('click', resetKnowledge);

//   // Check if we already have docs (on page load)
//   checkKnowledgeBase();
// }

// // ── Handle File Upload ────────────────────────────────────────────────────────
// async function handleFiles(files) {
//   const allowed = ['application/pdf', 'text/plain', 'text/markdown'];
//   const allowedExts = ['.pdf', '.txt', '.md'];

//   for (const file of files) {
//     const ext = '.' + file.name.split('.').pop().toLowerCase();
//     if (!allowedExts.includes(ext)) {
//       showToast('error', `❌ ${file.name} — unsupported type. Use PDF, TXT, or MD`);
//       continue;
//     }
//     await uploadFile(file);
//   }
// }

// async function uploadFile(file) {
//   setUploading(true);
//   showToast('info', `📤 Uploading ${file.name}…`);

//   const formData = new FormData();
//   formData.append('file', file);

//   try {
//     const res = await fetch(`${API_BASE}/upload`, {
//       method: 'POST',
//       body: formData,
//     });
//     const data = await res.json();

//     setUploading(false);

//     if (!res.ok || !data.success) {
//       throw new Error(data.error || 'Upload failed');
//     }

//     addDocBadge(data.filename, data.chunks);
//     updateKnowledgeStatus(true);
//     showToast('success', `✅ ${data.filename} — ${data.chunks} chunks indexed`);

//   } catch (err) {
//     setUploading(false);
//     showToast('error', `❌ Upload failed: ${err.message}`);
//   }
// }

// // ── UI Updates ────────────────────────────────────────────────────────────────
// function setUploading(active) {
//   if (!uploadProgress) return;
//   if (active) {
//     uploadProgress.classList.add('active');
//     uploadBar.style.width = '0%';
//     // Animate progress bar (fake, since we don't have progress events)
//     let progress = 0;
//     const interval = setInterval(() => {
//       progress += Math.random() * 15;
//       if (progress >= 90) {
//         clearInterval(interval);
//         progress = 90;
//       }
//       uploadBar.style.width = progress + '%';
//     }, 200);
//     uploadProgress._interval = interval;
//   } else {
//     if (uploadProgress._interval) {
//       clearInterval(uploadProgress._interval);
//       uploadProgress._interval = null;
//     }
//     uploadBar.style.width = '100%';
//     setTimeout(() => {
//       uploadProgress.classList.remove('active');
//       uploadBar.style.width = '0%';
//     }, 500);
//   }
// }

// function addDocBadge(filename, chunks) {
//   if (!docList) return;
//   const badge = document.createElement('div');
//   badge.className = 'doc-badge';
//   badge.innerHTML = `
//     <span>📄</span>
//     <span style="flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${filename}</span>
//     <span style="opacity:0.6;font-size:10px">${chunks} chunks</span>
//   `;
//   docList.appendChild(badge);
//   uploadedDocs.push(filename);
// }

// function updateKnowledgeStatus(hasKnowledge) {
//   if (!knowledgeStatus) return;
//   knowledgeStatus.textContent = hasKnowledge ? '🟢 Documents loaded' : '⚪ No documents';
//   knowledgeStatus.style.color = hasKnowledge ? 'var(--accent-green)' : 'var(--text-muted)';
// }

// async function checkKnowledgeBase() {
//   try {
//     const res = await fetch(`${API_BASE}/health`);
//     const data = await res.json();
//     updateKnowledgeStatus(data.has_documents);
//   } catch (e) {
//     // Server not running yet, ignore
//   }
// }

// async function resetKnowledge() {
//   if (!confirm('Reset the knowledge base? All uploaded documents will be removed.')) return;
//   try {
//     const res = await fetch(`${API_BASE}/reset-knowledge`, { method: 'POST' });
//     const data = await res.json();
//     if (data.success) {
//       if (docList) docList.innerHTML = '';
//       uploadedDocs.length = 0;
//       updateKnowledgeStatus(false);
//       showToast('success', '🗑️ Knowledge base reset');
//     }
//   } catch (err) {
//     showToast('error', 'Failed to reset knowledge base');
//   }
// }

/**
 * upload.js – Document upload handling for the RAG pipeline.
 * Supports drag-and-drop and click-to-upload.
 */

import { showToast } from './app.js';

const API_BASE = '/api';

// ── DOM References ────────────────────────────────────────────────────────────
const uploadZone     = document.getElementById('upload-zone');
const uploadInput    = document.getElementById('upload-input');
const uploadProgress = document.getElementById('upload-progress');
const uploadBar      = document.getElementById('upload-bar');
const docList        = document.getElementById('doc-list');
const knowledgeStatus = document.getElementById('knowledge-status');

const uploadedDocs = [];

// ── Initialization ────────────────────────────────────────────────────────────
export function initUpload() {
  if (!uploadZone) return;

  // Click to upload
  uploadZone.addEventListener('click', () => uploadInput.click());

  // File selected via file picker
  uploadInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
      handleFiles(Array.from(e.target.files));
      e.target.value = ''; // Reset so same file can be re-uploaded
    }
  });

  // Drag and drop
  uploadZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadZone.classList.add('drag-over');
  });

  uploadZone.addEventListener('dragleave', () => {
    uploadZone.classList.remove('drag-over');
  });

  uploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadZone.classList.remove('drag-over');
    const files = Array.from(e.dataTransfer.files);
    handleFiles(files);
  });

  // Reset knowledge base
  document.getElementById('btn-reset-kb')?.addEventListener('click', resetKnowledge);

  // Check if we already have docs (on page load)
  checkKnowledgeBase();
}

// ── Handle File Upload ────────────────────────────────────────────────────────
async function handleFiles(files) {
  const allowed = ['application/pdf', 'text/plain', 'text/markdown'];
  const allowedExts = ['.pdf', '.txt', '.md'];

  for (const file of files) {
    const ext = '.' + file.name.split('.').pop().toLowerCase();
    if (!allowedExts.includes(ext)) {
      showToast('error', `❌ ${file.name} — unsupported type. Use PDF, TXT, or MD`);
      continue;
    }
    await uploadFile(file);
  }
}

async function uploadFile(file) {
  setUploading(true);
  showToast('info', `📤 Uploading ${file.name}…`);

  const formData = new FormData();
  formData.append('file', file);

  try {
    const res = await fetch(`${API_BASE}/upload`, {
      method: 'POST',
      body: formData,
    });
    const data = await res.json();

    setUploading(false);

    if (!res.ok || !data.success) {
      throw new Error(data.error || 'Upload failed');
    }

    addDocBadge(data.filename, data.chunks);
    updateKnowledgeStatus(true);
    showToast('success', `✅ ${data.filename} — ${data.chunks} chunks indexed`);

  } catch (err) {
    setUploading(false);
    showToast('error', `❌ Upload failed: ${err.message}`);
  }
}

// ── UI Updates ────────────────────────────────────────────────────────────────
function setUploading(active) {
  if (!uploadProgress) return;
  if (active) {
    uploadProgress.classList.add('active');
    uploadBar.style.width = '0%';
    // Animate progress bar (fake, since we don't have progress events)
    let progress = 0;
    const interval = setInterval(() => {
      progress += Math.random() * 15;
      if (progress >= 90) {
        clearInterval(interval);
        progress = 90;
      }
      uploadBar.style.width = progress + '%';
    }, 200);
    uploadProgress._interval = interval;
  } else {
    if (uploadProgress._interval) {
      clearInterval(uploadProgress._interval);
      uploadProgress._interval = null;
    }
    uploadBar.style.width = '100%';
    setTimeout(() => {
      uploadProgress.classList.remove('active');
      uploadBar.style.width = '0%';
    }, 500);
  }
}

function addDocBadge(filename, chunks) {
  if (!docList) return;
  const badge = document.createElement('div');
  badge.className = 'doc-badge';
  badge.innerHTML = `
    <span>📄</span>
    <span style="flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${filename}</span>
    <span style="opacity:0.6;font-size:10px">${chunks} chunks</span>
  `;
  docList.appendChild(badge);
  uploadedDocs.push(filename);
}

function updateKnowledgeStatus(hasKnowledge) {
  if (!knowledgeStatus) return;
  knowledgeStatus.textContent = hasKnowledge ? '🟢 Documents loaded' : '⚪ No documents';
  knowledgeStatus.style.color = hasKnowledge ? 'var(--accent-green)' : 'var(--text-muted)';
}

async function checkKnowledgeBase() {
  try {
    const res = await fetch(`${API_BASE}/health`);
    const data = await res.json();
    updateKnowledgeStatus(data.has_documents);
  } catch (e) {
    // Server not running yet, ignore
  }
}

async function resetKnowledge() {
  if (!confirm('Reset the knowledge base? All uploaded documents will be removed.')) return;
  try {
    const res = await fetch(`${API_BASE}/reset-knowledge`, { method: 'POST' });
    const data = await res.json();
    if (data.success) {
      if (docList) docList.innerHTML = '';
      uploadedDocs.length = 0;
      updateKnowledgeStatus(false);
      showToast('success', '🗑️ Knowledge base reset');
    }
  } catch (err) {
    showToast('error', 'Failed to reset knowledge base');
  }
}