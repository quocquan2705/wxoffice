'use strict';

const assert = require('assert');
const { numberToVietnameseWords, formatVietnameseText } = require('./plugins/wx-tools/plugin');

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
