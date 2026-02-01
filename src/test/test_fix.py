#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# author: claude-sonnet-4-5-20250929
# python version: 3.10.16
"""测试脚本"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from fix_latexdiff import fix_math_formula

# 测试用例
test_cases = [
	# 实际可能会遇到的例子
	(
		r'\bm{x\'} \DIFadd{= }{\DIFadd{\bm{a}}\DIFadd{\left( }{\DIFadd{\bm{x}}} \DIFadd{\right)}',
		r'\DIFadd{ \bm{x\'} = \bm{a}\left( \bm{x} \right) }'
	),
	# 简单情况
	(
		r'a + \DIFadd{b} + c',
		r'\DIFadd{a + b + c}'
	),
	# 嵌套括号
	(
		r'\DIFadd{\frac{1}{2}} \left( \DIFadd{x + y} \right)',
		r'\DIFadd{\frac{1}{2} \left( x + y \right)}'
	),
	# 包含删除
	(
		r'a + \DIFdel{old} \DIFadd{new} + b',
		r'\DIFadd{a + new + b}'
	),
]

print("运行测试...\n")
for i, (input_text, expected) in enumerate(test_cases, 1):
	result = fix_math_formula(input_text)
	print(f"测试 {i}:")
	print(f"  输入:   {input_text}")
	print(f"  输出:   {result}")
	print(f"  期望:   {expected}")
	print()
