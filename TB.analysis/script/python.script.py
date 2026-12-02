import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
# 不管在哪个目录运行，都切到脚本所在的文件夹
os.chdir(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
# 1.读数据
df = pd.read_csv(r"D:\TB.csv",encoding="utf-8")
df.columns = ["user_id", "item_id", "brand", "item_name", "category",
              "cat_id", "behavior", "ts", "price", "qty"]
print("读入完成，共", len(df), "行")
# 2.看一下数据长什么样
print("行数：", df.shape[0])
print("列数：", df.shape[1])
print("表头：", df.columns.tolist())
print(df.head())
print("缺失值：")
print(df.isnull().sum())
print("行为类型：")
print(df["behavior"].value_counts())
print("品牌数：", df["brand"].nunique())
print("时间范围：", pd.to_datetime(df["ts"]).min(), "到", pd.to_datetime(df["ts"]).max())
df["time"] = pd.to_datetime(df["ts"])
buy = df[df["behavior"] == "buy"].copy()
buy["amount"] = buy["price"] * buy["qty"]
print("用户数：", df["user_id"].nunique())
print("有购买的用户数：", buy["user_id"].nunique())
print("订单数：", len(buy))
# 3.先试一下RFM
last = buy.groupby("user_id")["time"].max()
r = (pd.Timestamp("2026-01-01") - last).dt.days
f = buy.groupby("user_id")["time"].count()
m = buy.groupby("user_id")["amount"].sum()
rfm = pd.DataFrame({"R": r, "F": f, "M": m})
print(rfm.describe().round(1))
counts = buy.groupby("user_id").size()
repurchase_rate = (counts >= 2).sum() / len(counts) * 100
print("复购率：", round(repurchase_rate, 2), "%")
# 复购率快到98%了，平均每个人买5次，这个数据不太正常，用户分析先不做了
# 4.按品牌汇总，取前5
brand_money = buy.groupby("brand")["amount"].sum()
brand_num = buy.groupby("brand")["qty"].sum()
top5 = pd.DataFrame({"sales_money": brand_money, "sales_num": brand_num})
top5 = top5.sort_values("sales_money", ascending=False).head(5)
top5 = top5.reset_index()
print(top5)
# 5.按月汇总销售额
buy["month"] = buy["time"].dt.month
month_sales = buy.groupby("month")["amount"].sum()
print((month_sales / 10000).round(1))
# 6.品牌销售额柱状图
plt.figure(figsize=(8, 5))
x = top5["brand"]
y = top5["sales_money"] / 10000
plt.bar(x, y, color="skyblue")
for i in range(len(x)):
    plt.text(i, y.iloc[i] + 6, round(y.iloc[i], 1), ha="center")
plt.title("品牌销售额TOP5")
plt.xlabel("品牌")
plt.ylabel("销售额（万元）")
plt.savefig("品牌销售额.png", dpi=150, bbox_inches="tight")
# 7.每天销售额折线图
daily = buy.groupby(buy["time"].dt.date)["amount"].sum() / 10000
daily.index = pd.to_datetime(daily.index)
daily = daily[daily.index < pd.Timestamp("2025-12-31")]  # 31号只有1个多小时的数据，去掉
days = list(daily.index)
values = daily.values
plt.figure(figsize=(14, 5.5))
plt.plot(days, values, color="red", linewidth=1, marker="o", markersize=2)
# 把双11标出来
d11 = pd.Timestamp("2025-11-11")
plt.axvline(d11, color="gray", linestyle="--")
plt.text(d11, daily.max() * 0.9, "双11", ha="center", fontsize=10)
# 标一下最高的那天
peak_day = daily.idxmax()
plt.text(peak_day, daily.max() + 6, str(round(daily.max(), 1)) + "万", ha="center", fontsize=10)
tick_days = days[::7]
if tick_days[-1] != days[-1]:
    tick_days.append(days[-1])
labels = []
for d in tick_days:
    labels.append(str(d)[5:10])
plt.xticks(tick_days, labels, rotation=45)
plt.title("三个月销售额变化趋势")
plt.xlabel("日期")
plt.ylabel("销售额（万元）")
plt.ylim(0, daily.max() * 1.2)
plt.tight_layout()
plt.savefig("三个月销售额趋势.png", dpi=150, bbox_inches="tight")
# 8.各商品时段销量分布
buy["hour"] = buy["time"].dt.hour
heat = buy.pivot_table(index="category", columns="hour", values="qty", aggfunc="count", fill_value=0)
plt.figure(figsize=(10, 4.2))
sns.heatmap(heat, annot=True, fmt="d", cmap="RdYlGn_r", cbar=False)
plt.title("各商品时段销量分布")
plt.xlabel("小时")
plt.ylabel("")
plt.tight_layout()
plt.savefig("各商品时段销量分布.png", dpi=150, bbox_inches="tight")
# 9.每日销售额和订单量
# 12月31日只有凌晨1个多小时的数据，所以最后一天会掉得很厉害
day_money = buy.groupby(buy["time"].dt.date)["amount"].sum() / 10000
day_orders = buy.groupby(buy["time"].dt.date)["amount"].count()
fig, ax1 = plt.subplots(figsize=(12, 6))
ax1.plot(day_money.index, day_money.values, color="steelblue")
ax1.set_xlabel("日期")
ax1.set_ylabel("销售额（万元）")
ax1.grid(True, linestyle="--", alpha=0.5)
ax2 = ax1.twinx()
ax2.plot(day_orders.index, day_orders.values, color="#b04a5a")
ax2.set_ylabel("订单数量", color="#b04a5a")
ax2.tick_params(axis="y", colors="#b04a5a")
tick_days = list(day_money.index)[::7]
tick_labels = []
for d in tick_days:
    tick_labels.append(str(d))
ax1.set_xticks(tick_days)
ax1.set_xticklabels(tick_labels, fontsize=8)
ax1.margins(x=0.01)
plt.title("每日销售额与订单量趋势")
plt.tight_layout()
plt.savefig("每日销售额与订单量趋势.png", dpi=150, bbox_inches="tight")
plt.show()