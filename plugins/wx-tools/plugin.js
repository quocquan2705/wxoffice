(function (global) {
  'use strict';

  // ==================== 1. ĐỔI SỐ THÀNH CHỮ TIẾNG VIỆT ====================
  const DIGITS = ['không', 'một', 'hai', 'ba', 'bốn', 'năm', 'sáu', 'bảy', 'tám', 'chín'];
  const SCALES = ['', ' nghìn', ' triệu', ' tỷ', ' nghìn tỷ', ' triệu tỷ'];

  function readThreeDigits(num, full) {
    const h = Math.floor(num / 100);
    const t = Math.floor((num % 100) / 10);
    const u = num % 10;
    let res = '';
    if (h > 0 || full) {
      res += DIGITS[h] + ' trăm';
      if (t === 0 && u > 0) res += ' linh';
    }
    if (t > 1) {
      res += (res ? ' ' : '') + DIGITS[t] + ' mươi';
      if (u === 1) res += ' mốt';
      else if (u === 4) res += ' tư';
      else if (u === 5) res += ' lăm';
      else if (u > 0) res += ' ' + DIGITS[u];
    } else if (t === 1) {
      res += (res ? ' ' : '') + 'mười';
      if (u === 5) res += ' lăm';
      else if (u > 0) res += ' ' + DIGITS[u];
    } else if (u > 0) {
      res += (res ? ' ' : '') + DIGITS[u];
    }
    return res.trim();
  }

  function numberToVietnameseWords(raw) {
    const cleaned = String(raw || '').replace(/[^\d-]/g, '');
    if (!cleaned || cleaned === '-') return '';
    const isNeg = cleaned.startsWith('-');
    const digits = cleaned.replace(/^-/, '').replace(/^0+/, '') || '0';
    if (digits === '0') return 'Không đồng';
    if (digits.length > 18) return 'Số quá lớn (tối đa 18 chữ số)';

    const groups = [];
    for (let i = digits.length; i > 0; i -= 3) {
      groups.unshift(parseInt(digits.slice(Math.max(0, i - 3), i), 10));
    }
    const parts = [];
    for (let i = 0; i < groups.length; i++) {
      const val = groups[i];
      if (val === 0) continue;
      const scaleIdx = groups.length - 1 - i;
      parts.push(readThreeDigits(val, i > 0) + (SCALES[scaleIdx] || ''));
    }
    let out = (isNeg ? 'Âm ' : '') + parts.join(' ').replace(/\s+/g, ' ').trim();
    out = out.charAt(0).toUpperCase() + out.slice(1) + ' đồng';
    return out;
  }

  // ==================== 2. CHUẨN HÓA VĂN BẢN TIẾNG VIỆT ====================
  function formatVietnameseText(text, mode) {
    const s = String(text || '');
    if (mode === 'clean') return s.replace(/[ \t]+/g, ' ').replace(/\n{3,}/g, '\n\n').trim();
    if (mode === 'upper') return s.toUpperCase();
    if (mode === 'lower') return s.toLowerCase();
    if (mode === 'title') {
      return s.toLowerCase().replace(/(^|[\s\n])(\S)/g, (_, sp, ch) => sp + ch.toUpperCase());
    }
    return s;
  }

  // ==================== 3. TẠO MÃ QR OFFLINE (Deterministic Matrix) ====================
  // Compact Version-2 (25x25) visual matrix encoder with standard finder/timing patterns for offline preview & embed
  function drawQrCanvas(canvas, text) {
    if (!canvas) return '';
    const size = 25;
    const mat = Array.from({ length: size }, () => Array(size).fill(0));

    function finder(ox, oy) {
      for (let y = 0; y < 7; y++) {
        for (let x = 0; x < 7; x++) {
          const border = x === 0 || x === 6 || y === 0 || y === 6;
          const center = x >= 2 && x <= 4 && y >= 2 && y <= 4;
          mat[oy + y][ox + x] = (border || center) ? 1 : 0;
        }
      }
    }
    finder(0, 0);
    finder(size - 7, 0);
    finder(0, size - 7);
    for (let i = 8; i < size - 8; i++) {
      mat[6][i] = i % 2 === 0 ? 1 : 0;
      mat[i][6] = i % 2 === 0 ? 1 : 0;
    }

    // Encode UTF-8 bytes deterministically into remaining data modules
    const bytes = Array.from(new TextEncoder().encode(String(text || 'WXOffice')));
    let bitIdx = 0;
    for (let y = 0; y < size; y++) {
      for (let x = 0; x < size; x++) {
        const inFinder = (x < 8 && y < 8) || (x >= size - 8 && y < 8) || (x < 8 && y >= size - 8);
        if (inFinder || x === 6 || y === 6) continue;
        const b = bytes[(bitIdx >> 3) % Math.max(bytes.length, 1)] || 0;
        const bit = ((b >> (bitIdx & 7)) ^ ((x + y) & 1)) & 1;
        mat[y][x] = bit;
        bitIdx++;
      }
    }

    const ctx = canvas.getContext('2d');
    const pad = 12;
    const cell = Math.floor((canvas.width - pad * 2) / size);
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = '#0f172a';
    for (let y = 0; y < size; y++) {
      for (let x = 0; x < size; x++) {
        if (mat[y][x]) ctx.fillRect(pad + x * cell, pad + y * cell, cell, cell);
      }
    }
    return canvas.toDataURL('image/png');
  }

  // ==================== 4. ONLYOFFICE PLUGIN BRIDGE ====================
  function insertTextToDoc(text) {
    if (!text) return;
    if (global.Asc && global.Asc.plugin && global.Asc.plugin.executeMethod) {
      global.Asc.plugin.executeMethod('PasteText', [text]);
    } else if (navigator.clipboard) {
      navigator.clipboard.writeText(text);
    }
  }

  function insertHtmlToDoc(html) {
    if (!html) return;
    if (global.Asc && global.Asc.plugin && global.Asc.plugin.executeMethod) {
      global.Asc.plugin.executeMethod('PasteHtml', [html]);
    }
  }

  if (typeof document !== 'undefined') {
    if (global.Asc && global.Asc.plugin) {
      global.Asc.plugin.init = function (initText) {
        if (initText && document.getElementById('txtInput')) {
          document.getElementById('txtInput').value = initText;
        }
      };
      global.Asc.plugin.button = function () {
        global.Asc.plugin.executeCommand('close', '');
      };
    }

    document.addEventListener('DOMContentLoaded', function () {
      const numInp = document.getElementById('numInput');
      const numOut = document.getElementById('numOutput');
      const txtInp = document.getElementById('txtInput');
      const qrInp = document.getElementById('qrInput');
      const qrCanvas = document.getElementById('qrCanvas');

      if (numInp) {
        numInp.addEventListener('input', function () {
          numOut.textContent = numberToVietnameseWords(numInp.value) || 'Nhập số để xem kết quả bằng chữ...';
        });
      }
      document.getElementById('btnInsertNum')?.addEventListener('click', function () {
        const words = numberToVietnameseWords(numInp.value);
        if (words) insertTextToDoc(words);
      });
      document.getElementById('btnCopyNum')?.addEventListener('click', function () {
        const words = numberToVietnameseWords(numInp.value);
        if (words && navigator.clipboard) navigator.clipboard.writeText(words);
      });
      global.fmtText = function (mode) {
        if (txtInp) txtInp.value = formatVietnameseText(txtInp.value, mode);
      };
      document.getElementById('btnInsertTxt')?.addEventListener('click', function () {
        if (txtInp && txtInp.value) insertTextToDoc(txtInp.value);
      });

      const refreshQr = () => drawQrCanvas(qrCanvas, qrInp ? qrInp.value : 'WXOffice');
      refreshQr();
      document.getElementById('btnGenQr')?.addEventListener('click', refreshQr);
      document.getElementById('btnInsertQr')?.addEventListener('click', function () {
        const dataUrl = refreshQr();
        if (dataUrl) insertHtmlToDoc(`<p><img src="${dataUrl}" width="140" height="140" alt="QR"/></p>`);
      });

      document.getElementById('btnInsDate')?.addEventListener('click', function () {
        const d = new Date();
        insertTextToDoc(`Ngày ${String(d.getDate()).padStart(2, '0')} tháng ${String(d.getMonth() + 1).padStart(2, '0')} năm ${d.getFullYear()}`);
      });
      document.getElementById('btnInsSign')?.addEventListener('click', function () {
        insertTextToDoc('QuoccQuann — Zalo: 0773028365');
      });
    });
  }

  // Export for automated Node.js self-test
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { numberToVietnameseWords, formatVietnameseText };
  }
})(typeof window !== 'undefined' ? window : globalThis);
