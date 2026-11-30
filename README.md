# 欠拟合与过拟合的识别

本仓库包含第 11 讲 Q1–Q8 的工作单、实验代码、输入数据和运行结果。默认实验使用课程给定的划分和随机种子 1111。修改实验将 E4 的特征筛选数量从 20 改为 5。

- [作业工作单](worksheet.md)
- [三份输入数据及来源](data/README.md)
- [默认实验原始结果](results/baseline)
- [E4 修改实验原始结果](results/e4-k5)
- [按题汇总的 CSV 表](results/tables)
- [实验图 PNG](figures)

## 复现

在仓库根目录运行以下命令。安装依赖后，所有实验均使用本地数据。

```sh
python -m pip install -r requirements.txt
python scripts/run_experiments.py
python scripts/run_experiments.py --experiment E4 --k-select 5 --output-dir results/e4-k5
python scripts/plot_results.py
```

实验脚本和默认数据来自课程材料。实验脚本增加了输出目录和 E4 筛选数量参数。绘图脚本从实验 CSV 生成图片与汇总表。WDBC 来源与许可见数据说明。E6 和 E7 使用模拟数据。
