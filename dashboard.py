"""Create a seaborn PNG without importing matplotlib directly."""
from pathlib import Path
import seaborn as sns
import pandas as pd

def save_chart(category_scores, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = pd.DataFrame(list(category_scores.items()), columns=['Category','Risk'])
    plot = sns.catplot(data=data, x='Risk', y='Category', kind='bar', color='#3478b8', height=3.4, aspect=1.9)
    plot.set(xlim=(0,100), xlabel='Risk (%) — higher is worse', ylabel='')
    plot.figure.tight_layout()
    plot.savefig(path, dpi=100)
    plot.figure.clear()
    return path
