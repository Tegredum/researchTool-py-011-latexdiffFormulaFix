#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# author: claude-sonnet-4-5-20250929, Trae CN
# python version: 3.10.16
"""
LaTeX Diff Formula Fixer
修复 latexdiff 在数学公式中插入的 \DIFadd 和 \DIFdel 命令
"""

import re
import sys
from typing import List, Tuple


def find_matching_brace(text: str, start: int) -> int:
	"""
	找到与 start 位置的 { 匹配的 }
	
	Args:
		text: 文本内容
		start: 开始位置（应该是 { 的位置）
	
	Returns:
		匹配的 } 的位置，如果没找到返回 -1
	"""
	if start >= len(text) or text[start] != '{':
		return -1
	
	depth = 0
	for i in range(start, len(text)):
		if text[i] == '\\':
			# 跳过转义字符
			continue
		elif text[i] == '{':
			depth += 1
		elif text[i] == '}':
			depth -= 1
			if depth == 0:
				return i
	
	return -1


def extract_math_environments(text: str) -> List[Tuple[int, int, str, str]]:
	"""
	提取所有数学环境的位置和类型
	
	Returns:
		List of (start_pos, end_pos, start_delimiter, end_delimiter)
	"""
	environments = []
	
	# 数学环境模式
	patterns = [
		(r'\\\[', r'\\\]', r'\[', r'\]'),  # \[ ... \]
		(r'\\\(', r'\\\)', r'\(', r'\)'),  # \( ... \)
		(r'\$\$', r'\$\$', r'$$', r'$$'),  # $$ ... $$
		(r'(?<!\\)\$', r'(?<!\\)\$', r'$', r'$'),  # $ ... $
		(r'\\begin\{equation\*?\}', r'\\end\{equation\*?\}', None, None),
		(r'\\begin\{align\*?\}', r'\\end\{align\*?\}', None, None),
		(r'\\begin\{gather\*?\}', r'\\end\{gather\*?\}', None, None),
		(r'\\begin\{multline\*?\}', r'\\end\{multline\*?\}', None, None),
	]
	
	for start_pattern, end_pattern, start_delim, end_delim in patterns:
		pos = 0
		while pos < len(text):
			start_match = re.search(start_pattern, text[pos:])
			if not start_match:
				break
			
			start_pos = pos + start_match.start()
			start_text = start_match.group()
			
			# 对于 $ 符号，需要特殊处理避免匹配到同一个 $
			search_start = pos + start_match.end()
			
			end_match = re.search(end_pattern, text[search_start:])
			if not end_match:
				pos = search_start
				continue
			
			end_pos = search_start + end_match.end()
			end_text = end_match.group()
			
			if start_delim is None:
				start_delim = start_text
				end_delim = end_text
			
			environments.append((start_pos, end_pos, start_delim, end_delim))
			pos = end_pos
	
	# 按位置排序并去重
	environments.sort()
	
	# 去除重叠的环境（保留最外层的）
	filtered = []
	for env in environments:
		if not filtered or env[0] >= filtered[-1][1]:
			filtered.append(env)
	
	return filtered


def extract_dif_content(dif_text: str, command: str) -> str:
	"""
	从 \DIFadd{...} 或 \DIFdel{...} 中提取内容
	"""
	pattern = rf'\\{command}\{{'
	match = re.match(pattern, dif_text)
	if not match:
		return ''
	
	brace_start = len(match.group()) - 1
	brace_end = find_matching_brace(dif_text, brace_start)
	
	if brace_end == -1:
		return ''
	
	return dif_text[brace_start + 1:brace_end]


def fix_math_formula(formula: str) -> str:
	"""
	修复一个数学公式中的 \DIFadd 和 \DIFdel 命令
	"""
	# 检查是否包含 DIF 命令
	if not re.search(r'\\DIF(add|del|addbegin|addend|delbegin|delend)', formula):
		return formula
	
	# 处理 \DIFadd 和 \DIFdel
	for command in ['DIFadd', 'DIFdel']:
		pattern = rf'\\{command}\{{'
		
		if re.search(pattern, formula):
			# 提取所有被修改的内容
			contents = []
			temp = formula
			pos = 0
			
			while True:
				match = re.search(pattern, temp[pos:])
				if not match:
					break
				
				match_start = pos + match.start()
				brace_start = match_start + len(match.group()) - 1
				brace_end = find_matching_brace(temp, brace_start)
				
				if brace_end == -1:
					break
				
				content = temp[brace_start + 1:brace_end]
				contents.append(content)
				pos = brace_end + 1
			
			# 如果找到了 DIF 命令，将整个公式包裹起来
			if contents:
				# 移除所有的 \DIFadd{} 和 \DIFdel{}，保留内容
				cleaned = formula
				
				# 多次替换直到没有变化
				while True:
					old_cleaned = cleaned
					# 移除 \DIFadd{...}
					cleaned = re.sub(
						r'\\DIFadd\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}',
						r'\1',
						cleaned
					)
					# 移除 \DIFdel{...}（删除内容）
					cleaned = re.sub(
						r'\\DIFdel\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}',
						r'',
						cleaned
					)
					# 移除 DIFaddbegin/end 等
					cleaned = re.sub(r'\\DIFaddbegin\s*', '', cleaned)
					cleaned = re.sub(r'\\DIFaddend\s*', '', cleaned)
					cleaned = re.sub(r'\\DIFdelbegin\s*', '', cleaned)
					cleaned = re.sub(r'\\DIFdelend\s*', '', cleaned)
					
					if cleaned == old_cleaned:
						break
				
				# 根据原来的命令类型决定如何包裹
				if command == 'DIFadd':
					return rf'\{command}{{{cleaned}}}'
				else:  # DIFdel
					# 如果只有删除，返回空或保留原样
					if not re.search(r'\\DIFadd', formula):
						return rf'\{command}{{{cleaned}}}'
					
			return formula
	
	return formula


def process_latex_file(input_file: str, output_file: str = None):
	"""
	处理 LaTeX 文件
	
	Args:
		input_file: 输入文件路径
		output_file: 输出文件路径，如果为 None 则覆盖输入文件
	"""
	# 读取文件
	with open(input_file, 'r', encoding='utf-8') as f:
		content = f.read()
	
	# 提取所有数学环境
	math_envs = extract_math_environments(content)
	
	# 从后往前处理，避免位置偏移
	math_envs.reverse()
	
	fixed_count = 0
	for start_pos, end_pos, start_delim, end_delim in math_envs:
		original_formula = content[start_pos:end_pos]
		
		# 提取数学内容（去掉定界符）
		inner_start = start_pos + len(start_delim)
		inner_end = end_pos - len(end_delim)
		inner_content = content[inner_start:inner_end]
		
		# 修复公式
		fixed_content = fix_math_formula(inner_content)
		
		if fixed_content != inner_content:
			# 替换内容
			new_formula = start_delim + fixed_content + end_delim
			content = content[:start_pos] + new_formula + content[end_pos:]
			fixed_count += 1
			print(f"修复公式 (位置 {start_pos}-{end_pos}):")
			print(f"  原始: {original_formula[:100]}...")
			print(f"  修复: {new_formula[:100]}...")
			print()
	
	# 写入文件
	if output_file is None:
		output_file = input_file
	
	with open(output_file, 'w', encoding='utf-8') as f:
		f.write(content)
	
	print(f"处理完成！共修复 {fixed_count} 个公式。")
	print(f"输出文件: {output_file}")


def main():
	if len(sys.argv) < 2:
		# 从标准输入读取内容
		print("Reading content from standard input...")
		content = sys.stdin.read()
		
		# 处理内容
		math_envs = extract_math_environments(content)
		
		# 从后往前处理，避免位置偏移
		math_envs.reverse()
		
		fixed_count = 0
		for start_pos, end_pos, start_delim, end_delim in math_envs:
			original_formula = content[start_pos:end_pos]
			
			# 提取数学内容（去掉定界符）
			inner_start = start_pos + len(start_delim)
			inner_end = end_pos - len(end_delim)
			inner_content = content[inner_start:inner_end]
			
			# 修复公式
			fixed_content = fix_math_formula(inner_content)
			
			if fixed_content != inner_content:
				# 替换内容
				new_formula = start_delim + fixed_content + end_delim
				content = content[:start_pos] + new_formula + content[end_pos:]
				fixed_count += 1
				print(f"修复公式 (位置 {start_pos}-{end_pos}):")
				print(f"  原始: {original_formula[:100]}...")
				print(f"  修复: {new_formula[:100]}...")
				print()
		
		# 输出处理后的内容到标准输出
		sys.stdout.write(content)
		print(f"处理完成！共修复 {fixed_count} 个公式。")
		sys.exit(0)

	input_file = sys.argv[1]
	output_file = sys.argv[2] if len(sys.argv) > 2 else None
	
	process_latex_file(input_file, output_file)


if __name__ == '__main__':
	main()
