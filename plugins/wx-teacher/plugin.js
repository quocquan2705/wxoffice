(function (global) {
  'use strict';

  const SYMBOLS = [
    '±', '×', '÷', '≠', '≤', '≥',
    '≈', '∞', '√', '∛', '∑', '∫',
    'π', 'α', 'β', 'γ', 'Δ', 'Ω',
    '°C', '∠', '⊥', '∥', '△', '⇒',
    '⇔', '→', '⇌', '↑', '↓', '∈',
    'x²', 'x³', '½', '¼', 'H₂O', 'CO₂'
  ];

  function esc(s) {
    return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function buildExamHeaderHtml({ school, subject, time, code }) {
    return `<table style="width:100%;border-collapse:collapse;border:none;font-family:'Times New Roman',serif;color:#000000;">
      <tr>
        <td style="width:45%;border:none;text-align:center;vertical-align:top;padding:3px;">
          <div style="font-size:12pt;">SỞ GIÁO DỤC VÀ ĐÀO TẠO</div>
          <div style="font-size:12pt;font-weight:bold;">${esc(school || 'TRƯỜNG ...')}</div>
          <div style="font-size:12pt;font-style:italic;margin-top:2px;">ĐỀ CHÍNH THỨC</div>
        </td>
        <td style="width:55%;border:none;text-align:center;vertical-align:top;padding:3px;">
          <div style="font-size:12pt;font-weight:bold;">ĐỀ KIỂM TRA ĐỊNH KỲ</div>
          <div style="font-size:12pt;font-weight:bold;">MÔN: ${esc(subject || 'TOÁN')}</div>
          <div style="font-size:11.5pt;font-style:italic;">Thời gian làm bài: ${esc(time || '45 phút')} (không kể thời gian phát đề)</div>
          <div style="font-size:12pt;font-weight:bold;margin-top:3px;">Mã đề: ${esc(code || '101')}</div>
        </td>
      </tr>
    </table>
    <p style="font-family:'Times New Roman',serif;font-size:12.5pt;margin:8px 0;">Họ và tên học sinh: ...................................................... Lớp: ............. SBD: ..............</p>`;
  }

  function buildScoreBoxHtml() {
    return `<table style="width:100%;border-collapse:collapse;font-family:'Times New Roman',serif;font-size:12.5pt;color:#000;margin:8px 0;">
      <tr>
        <td style="width:25%;border:1px solid #000;text-align:center;font-weight:bold;padding:6px;">Điểm</td>
        <td style="width:75%;border:1px solid #000;text-align:center;font-weight:bold;padding:6px;">Lời phê của giáo viên</td>
      </tr>
      <tr>
        <td style="border:1px solid #000;height:68px;">&nbsp;</td>
        <td style="border:1px solid #000;height:68px;">&nbsp;</td>
      </tr>
    </table><p></p>`;
  }

  function buildCV5512Html(subject) {
    return `<div style="font-family:'Times New Roman',serif;font-size:13pt;color:#000;">
      <p style="text-align:center;font-weight:bold;font-size:14pt;">KẾ HOẠCH BÀI DẠY (THEO CÔNG VĂN 5512/BGDĐT)</p>
      <p style="text-align:center;"><b>Môn học:</b> ${esc(subject || '...')} &nbsp;|&nbsp; <b>Lớp:</b> ..... &nbsp;|&nbsp; <b>Thời lượng:</b> ... tiết</p>
      <p style="text-align:center;font-weight:bold;">TÊN BÀI HỌC: ...........................................................</p>
      <p><b>I. MỤC TIÊU</b></p>
      <p>1. Về kiến thức: ...</p>
      <p>2. Về năng lực: Năng lực chung và năng lực đặc thù môn học.</p>
      <p>3. Về phẩm chất: Chăm chỉ, trung thực, trách nhiệm.</p>
      <p><b>II. THIẾT BỊ DẠY HỌC VÀ HỌC LIỆU</b></p>
      <p>- Giáo viên: Kế hoạch bài dạy, máy chiếu, phiếu học tập.</p>
      <p>- Học sinh: Sách giáo khoa, vở ghi, dụng cụ học tập.</p>
      <p><b>III. TIẾN TRÌNH DẠY HỌC</b></p>
      <table style="width:100%;border-collapse:collapse;font-size:12.5pt;">
        <tr>
          <th style="width:55%;border:1px solid #000;padding:6px;text-align:center;">Hoạt động của Giáo viên và Học sinh</th>
          <th style="width:45%;border:1px solid #000;padding:6px;text-align:center;">Sản phẩm dự kiến / Nội dung ghi bảng</th>
        </tr>
        <tr>
          <td style="border:1px solid #000;padding:6px;"><b>Hoạt động 1: Khởi động (5 phút)</b><br/>- Chuyển giao nhiệm vụ:<br/>- Thực hiện nhiệm vụ:<br/>- Báo cáo, thảo luận:<br/>- Kết luận, nhận định:</td>
          <td style="border:1px solid #000;padding:6px;">Câu trả lời của học sinh và vấn đề đặt ra cho bài học mới.</td>
        </tr>
        <tr>
          <td style="border:1px solid #000;padding:6px;"><b>Hoạt động 2: Hình thành kiến thức mới (20 phút)</b><br/>...</td>
          <td style="border:1px solid #000;padding:6px;">Kiến thức trọng tâm học sinh cần ghi nhớ.</td>
        </tr>
        <tr>
          <td style="border:1px solid #000;padding:6px;"><b>Hoạt động 3: Luyện tập (12 phút)</b><br/>...</td>
          <td style="border:1px solid #000;padding:6px;">Lời giải bài tập áp dụng.</td>
        </tr>
        <tr>
          <td style="border:1px solid #000;padding:6px;"><b>Hoạt động 4: Vận dụng (8 phút)</b><br/>...</td>
          <td style="border:1px solid #000;padding:6px;">Bài tập thực tiễn / nhiệm vụ về nhà.</td>
        </tr>
      </table>
    </div><p></p>`;
  }

  // ==================== TRỘN ĐỀ TRẮC NGHIỆM + TỰ ĐỘNG TẠO ĐÁP ÁN ====================
  function parseQuiz(rawText) {
    const lines = String(rawText || '').replace(/\r/g, '').split('\n').map(l => l.trim()).filter(Boolean);
    const questions = [];
    let cur = null;

    for (const line of lines) {
      const optMatch = line.match(/^(\*?)([A-D])[.)]\s*(.+)$/i);
      if (optMatch && cur) {
        cur.options.push({ correct: optMatch[1] === '*', text: optMatch[3].trim() });
      } else {
        const qText = line.replace(/^(?:Câu|Question)\s*\d+\s*[:.)]?\s*/i, '').trim();
        cur = { question: qText, options: [] };
        questions.push(cur);
      }
    }
    return questions.filter(q => q.question && q.options.length >= 2);
  }

  function shuffleArray(arr, rng) {
    const a = arr.slice();
    const rand = rng || Math.random;
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(rand() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  function shuffleQuiz(rawText, code, rng) {
    const parsed = parseQuiz(rawText);
    if (!parsed.length) return null;
    const shuffledQs = shuffleArray(parsed, rng).map(q => ({
      question: q.question,
      options: shuffleArray(q.options, rng)
    }));

    const letters = ['A', 'B', 'C', 'D', 'E', 'F'];
    const answerKey = [];
    const blocks = [];

    shuffledQs.forEach((q, idx) => {
      const qNum = idx + 1;
      let correctLetter = '?';
      const optsHtml = q.options.map((o, oi) => {
        const L = letters[oi] || String(oi + 1);
        if (o.correct) correctLetter = L;
        return `<div style="margin-left:18px;"><b>${L}.</b> ${esc(o.text)}</div>`;
      }).join('');
      answerKey.push({ num: qNum, ans: correctLetter });
      blocks.push(`<p style="margin:6px 0 2px;"><b>Câu ${qNum}:</b> ${esc(q.question)}</p>${optsHtml}`);
    });

    const ansCells = answerKey.map(a => `<td style="border:1px solid #000;padding:4px 8px;text-align:center;"><b>${a.num}</b><br/>${a.ans}</td>`).join('');
    const html = `<div style="font-family:'Times New Roman',serif;font-size:13pt;color:#000;">
      <p style="font-weight:bold;">PHẦN TRẮC NGHIỆM (Mã đề ${esc(code || '101')})</p>
      ${blocks.join('')}
      <p style="font-weight:bold;margin-top:14px;">BẢNG ĐÁP ÁN — MÃ ĐỀ ${esc(code || '101')}</p>
      <table style="border-collapse:collapse;font-size:12pt;"><tr>${ansCells}</tr></table>
    </div><p></p>`;

    return { count: shuffledQs.length, answerKey, html };
  }

  // ==================== PLUGIN BRIDGE ====================
  function pasteText(t) {
    if (global.Asc && global.Asc.plugin && global.Asc.plugin.executeMethod) {
      global.Asc.plugin.executeMethod('PasteText', [t]);
    }
  }
  function pasteHtml(h) {
    if (global.Asc && global.Asc.plugin && global.Asc.plugin.executeMethod) {
      global.Asc.plugin.executeMethod('PasteHtml', [h]);
    }
  }

  if (typeof document !== 'undefined') {
    if (global.Asc && global.Asc.plugin) {
      global.Asc.plugin.init = function () {};
      global.Asc.plugin.button = function () { global.Asc.plugin.executeCommand('close', ''); };
    }

    document.addEventListener('DOMContentLoaded', function () {
      const symGrid = document.getElementById('symGrid');
      if (symGrid) {
        SYMBOLS.forEach(sym => {
          const b = document.createElement('button');
          b.className = 'sym-btn';
          b.textContent = sym;
          b.title = 'Chèn ' + sym;
          b.addEventListener('click', () => pasteText(sym));
          symGrid.appendChild(b);
        });
      }

      const getMeta = () => ({
        school: document.getElementById('tSchool')?.value,
        subject: document.getElementById('tSubject')?.value,
        time: document.getElementById('tTime')?.value,
        code: document.getElementById('tCode')?.value
      });

      document.getElementById('btnExamHdr')?.addEventListener('click', () => pasteHtml(buildExamHeaderHtml(getMeta())));
      document.getElementById('btnScoreBox')?.addEventListener('click', () => pasteHtml(buildScoreBoxHtml()));
      document.getElementById('btnCV5512')?.addEventListener('click', () => pasteHtml(buildCV5512Html(getMeta().subject)));

      document.getElementById('btnShuffleQuiz')?.addEventListener('click', () => {
        const raw = document.getElementById('quizInput')?.value || '';
        const msg = document.getElementById('quizMsg');
        const res = shuffleQuiz(raw, getMeta().code);
        if (!res) {
          if (msg) msg.textContent = 'Nhập ít nhất 1 câu hỏi có đáp án A. B. (đặt * trước đáp án đúng).';
          return;
        }
        pasteHtml(res.html);
        if (msg) msg.textContent = `✓ Đã trộn ${res.count} câu + chèn Bảng Đáp Án (Mã đề ${getMeta().code || '101'})!`;
      });
    });
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { parseQuiz, shuffleQuiz, buildExamHeaderHtml, buildCV5512Html };
  }
})(typeof window !== 'undefined' ? window : globalThis);
