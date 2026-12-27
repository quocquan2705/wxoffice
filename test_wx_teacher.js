'use strict';

const assert = require('assert');
const { parseQuiz, shuffleQuiz, buildExamHeaderHtml, buildCV5512Html } = require('./plugins/wx-teacher/plugin');

const sample = `
Câu 1: Thủ đô Việt Nam là?
A. Đà Nẵng
*B. Hà Nội
C. Huế
D. Cần Thơ

Câu 2: 2 + 2 bằng mấy?
*A. 4
B. 5
C. 6
D. 7
`;

const parsed = parseQuiz(sample);
assert.strictEqual(parsed.length, 2);
assert.strictEqual(parsed[0].options.filter(o => o.correct).length, 1);

const res = shuffleQuiz(sample, '204', () => 0.3);
assert.strictEqual(res.count, 2);
assert.strictEqual(res.answerKey.length, 2);
assert(res.answerKey.every(a => ['A', 'B', 'C', 'D'].includes(a.ans)));
assert(res.html.includes('BẢNG ĐÁP ÁN — MÃ ĐỀ 204'));
assert(buildExamHeaderHtml({ school: 'THPT A', subject: 'TOÁN', time: '45 phút', code: '101' }).includes('SỞ GIÁO DỤC VÀ ĐÀO TẠO'));
assert(buildCV5512Html('VẬT LÝ').includes('CÔNG VĂN 5512/BGDĐT'));

console.log('ALL WX TEACHER PLUGIN TESTS PASSED');
