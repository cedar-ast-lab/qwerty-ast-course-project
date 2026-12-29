# qwerty AST 静态分析工具

Python AST 代码质量静态分析项目


使用 Python 开源标准库 ast、tokenize、argparse、unittest，实现不执行目标程序的代码质量检查。项目独立编写，教学样例由本项目构造；未复制其他作业或现有分析器实现。

## 快速运行

需要 Python 3.10 或更高版本，无第三方运行依赖。在本目录运行：

```sh
python qwerty.py examples/before.py
python qwerty.py examples/after.py --fail-on-findings
python qwerty.py . --output results/project.json
python -m unittest discover -s tests -v
python experiments.py
```

默认函数长度阈值为50行，复杂度阈值为10；严格超过才告警。可用 `--max-lines`、`--max-complexity` 调整。JSON 包含文件、函数指标、告警、解析错误及汇总。默认存在告警也返回0；加 `--fail-on-findings` 时存在告警返回1；文件解析失败返回2，参数错误也返回2。

## 规则与边界

- Q001：不带异常类型的 except。
- Q002：函数参数默认值为列表、字典、集合字面量或对应推导式。不追踪变量别名，不识别 list() 等调用。
- Q003：函数从 def 到末行的物理行跨度超过阈值，包括内部注释、空行和嵌套定义，不包括装饰器。
- Q004：按项目定义的决策节点计数衡量结构复杂度，细则见报告。不是完整控制流图圈复杂度。

默认排除 .git、.venv、venv、__pycache__，跳过符号链接文件。AST 节点遍历和递归解析仍可能受极端大文件影响，本工具不承诺对恶意资源消耗输入提供隔离。工具仅生成提示，不自动修改源码。

## 目录

qwerty.py 为分析器；tests/ 为测试；examples/ 为对照样例；experiments.py 为实验复现入口；results/ 保存真实运行证据；docs/ 为课程报告；.github/workflows/ 为持续集成配置。分析器核心类名为 qwerty，满足课程命名约束。

## 实验数据

results/manifest.json 记录当前 Python 版本及五个 CPython 标准库模块的 SHA256。源码直接读取当前解释器标准库，不随项目复制分发。不同 Python 版本的结果可能变化。报告数字对应本次随附 JSON，重新运行将覆盖这些结果。

## 项目使用

项目地址：https://github.com/cedar-ast-lab/qwerty-ast-course-project

源码、测试、实验记录和技术报告在本仓库提供。请参见上述命令运行分析器和测试。

## 开源许可

项目原创代码采用 MIT License。使用的 Python 标准库依照 Python Software Foundation 许可分发；参考资料见报告。工作流使用 GitHub 官方 Actions，仅在上传后运行；当前结果不是远程 CI 运行证明。

## 报告排版复现

报告采用 Nature 风格双栏排版。可选构建脚本 build_pdf_nature.py 需要 reportlab 与 pypdfium2，并使用 Windows 宋体和黑体字体；这些仅用于生成报告，不是分析器运行依赖。



