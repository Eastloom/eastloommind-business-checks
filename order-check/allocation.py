"""两名销售各查到 150 件可用，各要 100 件，能同时答应吗？

东织AI（Eastloommind，广州东织彤雅网络科技有限责任公司）
运行 python3 allocation.py 即可复现。文字和代码含 AI 生成内容。
模拟同仓同款整批预留，不拆单。每单先读后写，共六种合法顺序。
对照方案按查询结果放行，改进方案在写入时重新检查可用量。
预期 6 种顺序中对照方案超卖 4 次，重新检查后超卖 0 次。
这是穷举的顺序数，不代表真实超卖率。写入在模拟中视作原子操作。
接入 ERP 时应由库存系统原子校验并扣减，另测重试、释放与跨仓调拨。
仅供公开展示，保留权利，详见仓库 NOTICE.md。
"""
from itertools import permutations


def simulate(order, recheck, available=150, need=100):
    seen, accepted = {}, []
    for event in order:
        who, action = event
        if action == "读":
            seen[who] = available
        else:
            basis = available if recheck else seen[who]
            if basis >= need:
                available -= need
                accepted.append(who)
    return available, accepted


if __name__ == "__main__":
    rows = []
    for order in permutations(["甲读", "甲写", "乙读", "乙写"]):
        if any(order.index(w + "读") > order.index(w + "写") for w in "甲乙"):
            continue
        naive, safe = simulate(order, False), simulate(order, True)
        assert safe[0] == 50 and len(safe[1]) == 1
        assert simulate(order, True, 200)[0] == 0
        assert simulate(order, True, 99) == (99, [])
        rows.append((naive[0], safe[0]))
        print(" ".join(order), "只看查询", naive, "写入复核", safe)
    counts = [sum(pair[i] < 0 for pair in rows) for i in (0, 1)]
    assert len(rows) == 6 and counts == [4, 0]
    print("超卖顺序数", *counts)
