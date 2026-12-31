"""Inspect synthetic viral, spike and stale SKU scores at two cutoffs."""
from backend.conversation import ConversationMessage, ShoppingSession, turn
from backend.recommend import Catalog, Engine, Settings, demo_catalog


def main():
    for day in (5,11):
        cat = Catalog(demo_catalog().rows,day)
        for text in ("Loves technology","Hates technology"):
            state = turn(ShoppingSession(),ConversationMessage(text=text))
            for cap in (0,.06):
                e = Engine(cat,state,Settings(trend=cap))
                print(day,text,cap,{cat.scenarios[i]: round(float(e.base[i]),4) for i in (0,4,5)})


if __name__ == "__main__":
    main()
