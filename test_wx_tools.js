'use strict';

const assert = require('assert');
const { ND30_SPEC, insertND30HeaderHtml, insertND30SignHtml, numberToVietnameseWords, formatVietnameseText } = require('./plugins/wx-tools/plugin');

// NĐ 30/2020/NĐ-CP spec & template assertions
assert.strictEqual(ND30_SPEC.fontFamily, 'Times New Roman');
assert.strictEqual(ND30_SPEC.marginLeftTwips, 1701); // 30mm
assert.strictEqual(ND30_SPEC.marginRightTwips, 850); // 15mm
assert.strictEqual(ND30_SPEC.marginTopTwips, 1134);  // 20mm
assert.strictEqual(ND30_SPEC.firstLineIndentTwips, 720); // 1.27cm
assert(insertND30HeaderHtml().includes('CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM'));
assert(insertND30SignHtml().includes('Nơi nhận:'));

assert.strictEqual(numberToVietnameseWords('0'), 'Không đồng');
assert.strictEqual(numberToVietnameseWords('15500000'), 'Mười lăm triệu năm trăm nghìn đồng');
assert.strictEqual(numberToVietnameseWords('15.500.000'), 'Mười lăm triệu năm trăm nghìn đồng');
assert.strictEqual(numberToVietnameseWords('105'), 'Một trăm linh năm đồng');
assert.strictEqual(numberToVietnameseWords('21'), 'Hai mươi mốt đồng');
assert.strictEqual(numberToVietnameseWords('1000000000'), 'Một tỷ đồng');
assert.strictEqual(numberToVietnameseWords('-50000'), 'Âm năm mươi nghìn đồng');

assert.strictEqual(formatVietnameseText('  xin   chào   bạn  ', 'clean'), 'xin chào bạn');
assert.strictEqual(formatVietnameseText('wxoffice việt nam', 'title'), 'Wxoffice Việt Nam');
assert.strictEqual(formatVietnameseText('wxoffice', 'upper'), 'WXOFFICE');
assert.strictEqual(formatVietnameseText('WXOFFICE', 'lower'), 'wxoffice');

console.log('ALL WX TOOLS PLUGIN TESTS PASSED');
