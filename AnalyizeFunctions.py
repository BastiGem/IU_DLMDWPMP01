import os
import sqlalchemy as db
from sqlalchemy import select, func, case, and_, or_

def main():
    path = os.getcwd()
    print("Aktuelles Arbeitsverzeichnis:", path)
    db_file = os.path.join(path, "warehousemanagement_Example.db")
    # Erstellen einer SQLite-Datenbank und einer Verbindung dazu
    engine = db.create_engine(f"sqlite:///{db_file}")

    # ein DB-Verbindungsobjekt erzeugen
    connection = engine.connect()
    try:
        metadata = db.MetaData()
        metadata.reflect(bind=engine)

        def show_menu():
            print("\nMenu")
            print("a) Lagerverfügbarkeit eines Artikels anzeigen")
            print("b) Lagerinventar anzeigen")
            print("c) Welcher Stapel wird als nächstes ausgelagert?")
            print("d) Beenden")

        actions = {}

        def action_a():
            item = metadata.tables["Item"]
            storageplace = metadata.tables["Storageplace"]
            
            articleId = int(input("\nGeben Sie bitte die gesuchte Artikelnummer ein:"))

            statement_a = (
                select(
                    func.sum(
                        case(
                            (item.c.Blocked == 0, item.c.Amount),
                            else_=0
                        )
                    ).label("availableAmount"),
                    func.sum(
                        case(
                            (item.c.Blocked == 1, item.c.Amount),
                            else_=0
                        )
                    ).label("blockedAmount")
                )
                .select_from(item.join(storageplace, item.c.ID == storageplace.c.ItemID))
                .where(item.c.ArticleID == articleId)
            )

            # Selektion durchführen
            queryResult_a = connection.execute(statement_a).one()
            availableAmount = queryResult_a.availableAmount
            blockedAmount = queryResult_a.blockedAmount
            
            if queryResult_a == (None, None):
                print(f"Der Artikel {articleId} ist nicht bekannt.")
            else:
                print(f"Von dem Artikel {articleId} befinden sich {availableAmount + blockedAmount} Dielen im Lager.")
                print(f"Davon sind {availableAmount} Dielen verfügbar und {blockedAmount} Dielen blockiert.")

        def action_b():
            item = metadata.tables["Item"]
            storageplace = metadata.tables["Storageplace"]

            statement_b = (
                select(
                    item.c.ArticleID.label("articleId"),
                    func.sum(item.c.Amount).label("amount")
                )
                .select_from(storageplace.join(item, storageplace.c.ItemID == item.c.ID ))
                .where(storageplace.c.Occupied == 1)
                .where(storageplace.c.ItemID.is_not(None))
                .group_by(item.c.ArticleID)
            )

            # Selektion durchführen
            queryResult_b = connection.execute(statement_b).all()
            
            print("\nLagerinventar:")
            for row in queryResult_b:
                print(f"Artikel {row.articleId}: {row.amount} Dielen")

        def action_c():
            item = metadata.tables["Item"]
            storeOutJob = metadata.tables["StoreOutJob"]
            storageplace = metadata.tables["Storageplace"]
            position = metadata.tables["Position"]
            
            runningJob = (
                select(
                    storeOutJob.c.Article.label("article"),
                    storeOutJob.c.Blockingreason.label("blockingreason"),
                    storeOutJob.c.TargetPositonID.label("targetPositionID")
                )
                .where(storeOutJob.c.RemainingAmount > 0)
                .where(storeOutJob.c.Jobstate == "Running")
            ).cte("runningJob")

            statement_c = (
                select(
                    item.c.ID.label("itemId"),
                    storageplace.c.ID.label("storageplaceId"),
                    position.c.Designation.label("target")
                )
                .select_from(
                    item
                    .join(runningJob, item.c.ArticleID == runningJob.c.article)
                    .join(storageplace, item.c.ID == storageplace.c.ItemID)
                    .join(position, runningJob.c.targetPositionID == position.c.ID)
                )
                .where(item.c.MarkedForOutbound == 0)
                .where(item.c.Storetime.is_not(None))
                .where(
                    or_(
                        and_(runningJob.c.blockingreason.is_(None), item.c.Blockingreason.is_(None)),
                        and_(runningJob.c.blockingreason.is_not(None),
                            item.c.Blockingreason == runningJob.c.blockingreason),
                    )
                )
                .order_by(item.c.Storetime)
            )
            # Selektion durchführen
            queryResult_c = connection.execute(statement_c).first()
            print(f"Als nächstes wird der Stapel mit der ID {queryResult_c.itemId} von dem Lagerplatz {queryResult_c.storageplaceId} an die Position {queryResult_c.target} ausgelagert.")
            
        actions["a"] = action_a
        actions["b"] = action_b
        actions["c"] = action_c
        actions["d"] = lambda: print("Beenden ...")
    
        while True:
            show_menu()
            choice = input("Bitte Option wählen [a/b/c/d]: ").strip().lower()
            if choice == "d":
                actions["d"]()
                break
            if choice in actions:
                actions[choice]()
            else:
                print("\nUngültige Eingabe.")
    finally:
        connection.close()
        engine.dispose()

if __name__ == "__main__":
    main()

