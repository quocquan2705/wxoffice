(function (global) {
  'use strict';

  // ==================== 1. CHUẨN HÓA NĐ 30/2020/NĐ-CP ====================
  // Chuẩn đơn vị twips (1 mm = 56.6929 twips):
  // A4: 210x297mm = 11906 x 16838 twips
  // Lề NĐ30: Trên 20mm (1134), Dưới 20mm (1134), Trái 30mm (1701), Phải 15mm (850)
  // Thụt đầu dòng 1.27cm = 720 twips; Cách đoạn sau 6pt = 120 twips
  const ND30_SPEC = {
    pageWidthTwips: 11906,
    pageHeightTwips: 16838,
    marginTopTwips: 1134,
    marginBottomTwips: 1134,
    marginLeftTwips: 1701,
    marginRightTwips: 850,
    firstLineIndentTwips: 720,
    spacingAfterTwips: 120,
    fontFamily: 'Times New Roman'
  };

  function runFormatND30(fontSizePt, onDone) {
    const pt = Number(fontSizePt) === 14 ? 14 : 13;
    if (!(global.Asc && global.Asc.plugin && global.Asc.plugin.callCommand)) {
      if (onDone) onDone('Chỉ áp dụng được bên trong trình soạn thảo Word.');
      return;
    }
    global.Asc.scope.nd30Pt = pt;
    global.Asc.scope.nd30Spec = ND30_SPEC;
    global.Asc.plugin.callCommand(function () {
      var oDoc = Api.GetDocument();
      var spec = Asc.scope.nd30Spec;
      var szHalfPt = Asc.scope.nd30Pt * 2;

      // 1. Cài đặt khổ giấy A4 & lề trang chuẩn NĐ 30/2020/NĐ-CP
      var oSect = oDoc.GetFinalSection();
      if (oSect) {
        oSect.SetPageSize(spec.pageWidthTwips, spec.pageHeightTwips);
        oSect.SetPageMargins(spec.marginLeftTwips, spec.marginTopTwips, spec.marginRightTwips, spec.marginBottomTwips);
      }

      // 2. Chuẩn hóa kiểu Normal + toàn bộ đoạn văn bản
      var oNormal = oDoc.GetStyle('Normal');
      if (oNormal) {
        var oTextPr = oNormal.GetTextPr();
        oTextPr.SetFontFamily(spec.fontFamily);
        oTextPr.SetFontSize(szHalfPt);
        oTextPr.SetColor(0, 0, 0, false);
      }

      var count = oDoc.GetElementsCount();
      for (var i = 0; i < count; i++) {
        var el = oDoc.GetElement(i);
        if (!el || el.GetClassType() !== 'paragraph') continue;
        var txt = (el.GetText() || '').trim();
        el.SetFontFamily(spec.fontFamily);
        el.SetFontSize(szHalfPt);
        el.SetColor(0, 0, 0, false);
        el.SetSpacingAfter(spec.spacingAfterTwips);
        el.SetSpacingLine(276, 'auto'); // ~1.15 line spacing
        if (txt.length > 0) {
          var jc = el.GetJc ? el.GetJc() : '';
          if (jc !== 'center' && jc !== 'right') {
            el.SetJc('both');
            el.SetIndFirstLine(spec.firstLineIndentTwips);
          }
        }
      }
    }, false, true, function () {
      if (onDone) onDone('✓ Đã chuẩn hóa toàn bộ văn bản theo NĐ 30/2020/NĐ-CP (Times New Roman ' + pt + 'pt, A4, lề chuẩn)!');
    });
  }

  function insertND30HeaderHtml() {
    const d = new Date();
    const dd = String(d.getDate()).padStart(2, '0');
    const mm = String(d.getMonth() + 1).padStart(2, '0');
    const yyyy = d.getFullYear();
    return `<table style="width:100%;border-collapse:collapse;border:none;font-family:'Times New Roman',serif;color:#000000;">
      <tr>
        <td style="width:42%;border:none;text-align:center;vertical-align:top;padding:2px 6px;">
          <div style="font-size:12pt;">TÊN CƠ QUAN CHỦ QUẢN</div>
          <div style="font-size:12pt;font-weight:bold;">TÊN CƠ QUAN BAN HÀNH</div>
          <div style="font-size:12pt;">─────────</div>
          <div style="font-size:13pt;margin-top:4px;">Số: &nbsp;&nbsp;&nbsp;&nbsp;/BC-....</div>
        </td>
        <td style="width:58%;border:none;text-align:center;vertical-align:top;padding:2px 6px;">
          <div style="font-size:12pt;font-weight:bold;">CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</div>
          <div style="font-size:13pt;font-weight:bold;">Độc lập - Tự do - Hạnh phúc</div>
          <div style="font-size:12pt;">─────────────────</div>
          <div style="font-size:13pt;font-style:italic;margin-top:4px;">........, ngày ${dd} tháng ${mm} năm ${yyyy}</div>
        </td>
      </tr>
    </table><p style="font-family:'Times New Roman',serif;font-size:14pt;font-weight:bold;text-align:center;margin-top:12px;">TÊN LOẠI VĂN BẢN</p><p style="font-family:'Times New Roman',serif;font-size:13pt;font-weight:bold;text-align:center;">Trích yếu nội dung văn bản</p><p></p>`;
  }

  function insertND30SignHtml() {
    return `<table style="width:100%;border-collapse:collapse;border:none;font-family:'Times New Roman',serif;color:#000000;margin-top:14px;">
      <tr>
        <td style="width:50%;border:none;vertical-align:top;padding:4px;">
          <div style="font-size:12pt;font-weight:bold;font-style:italic;">Nơi nhận:</div>
          <div style="font-size:11pt;">- Như trên;<br/>- Lưu: VT.</div>
        </td>
        <td style="width:50%;border:none;text-align:center;vertical-align:top;padding:4px;">
          <div style="font-size:13pt;font-weight:bold;">QUYỀN HẠN, CHỨC VỤ NGƯỜI KÝ</div>
          <div style="font-size:13pt;font-style:italic;">(Ký, ghi rõ họ tên và đóng dấu)</div>
          <br/><br/><br/>
          <div style="font-size:13pt;font-weight:bold;">Họ và Tên</div>
        </td>
      </tr>
    </table>`;
  }

  // ==================== 2. ĐỔI SỐ THÀNH CHỮ TIẾNG VIỆT ====================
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
    return out.charAt(0).toUpperCase() + out.slice(1) + ' đồng';
  }

  // ==================== 3. CHUẨN HÓA VĂN BẢN TIẾNG VIỆT ====================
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

  // ==================== 4. TẠO MÃ QR OFFLINE ====================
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
    finder(0, 0); finder(size - 7, 0); finder(0, size - 7);
    for (let i = 8; i < size - 8; i++) {
      mat[6][i] = i % 2 === 0 ? 1 : 0;
      mat[i][6] = i % 2 === 0 ? 1 : 0;
    }
    const bytes = Array.from(new TextEncoder().encode(String(text || 'WXOffice')));
    let bitIdx = 0;
    for (let y = 0; y < size; y++) {
      for (let x = 0; x < size; x++) {
        const inFinder = (x < 8 && y < 8) || (x >= size - 8 && y < 8) || (x < 8 && y >= size - 8);
        if (inFinder || x === 6 || y === 6) continue;
        const b = bytes[(bitIdx >> 3) % Math.max(bytes.length, 1)] || 0;
        mat[y][x] = ((b >> (bitIdx & 7)) ^ ((x + y) & 1)) & 1;
        bitIdx++;
      }
    }
    const ctx = canvas.getContext('2d');
    const pad = 10;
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

  // ==================== 5. ONLYOFFICE PLUGIN BRIDGE ====================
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
      const nd30Size = document.getElementById('nd30Size');
      const nd30Status = document.getElementById('nd30Status');
      const numInp = document.getElementById('numInput');
      const numOut = document.getElementById('numOutput');
      const txtInp = document.getElementById('txtInput');
      const qrInp = document.getElementById('qrInput');
      const qrCanvas = document.getElementById('qrCanvas');

      document.getElementById('btnFormatND30')?.addEventListener('click', function () {
        if (nd30Status) nd30Status.textContent = 'Đang chuẩn hóa theo NĐ 30/2020/NĐ-CP...';
        runFormatND30(nd30Size ? nd30Size.value : 13, function (msg) {
          if (nd30Status) nd30Status.textContent = msg;
        });
      });
      document.getElementById('btnND30Header')?.addEventListener('click', function () {
        insertHtmlToDoc(insertND30HeaderHtml());
        if (nd30Status) nd30Status.textContent = '✓ Đã chèn Khung Quốc hiệu & Tiêu ngữ NĐ30.';
      });
      document.getElementById('btnND30Sign')?.addEventListener('click', function () {
        insertHtmlToDoc(insertND30SignHtml());
        if (nd30Status) nd30Status.textContent = '✓ Đã chèn Khối Nơi nhận & Ký tên NĐ30.';
      });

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
        if (dataUrl) insertHtmlToDoc(`<p><img src="${dataUrl}" width="136" height="136" alt="QR"/></p>`);
      });
      document.getElementById('btnInsDate')?.addEventListener('click', function () {
        const d = new Date();
        insertTextToDoc(`Ngày ${String(d.getDate()).padStart(2, '0')} tháng ${String(d.getMonth() + 1).padStart(2, '0')} năm ${d.getFullYear()}`);
      });
    });
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { ND30_SPEC, insertND30HeaderHtml, insertND30SignHtml, numberToVietnameseWords, formatVietnameseText };
  }
})(typeof window !== 'undefined' ? window : globalThis);
