import sqlalchemy as db
import os
from sqlalchemy import Integer, String, Boolean, DateTime, ForeignKey
from datetime import datetime

print("Aktuelles Arbeitsverzeichnis:", os.getcwd())

#Eingaben fuer die Konfiguration
storageId = int(input("Welche 2-stellige ID bekommt das Lager?"))
shelfCount = int(input("Aus wie vielen Regalsegmenten besteht das Lager?"))
columnCount = int(input("Wie viele Spalten hat ein Regal?"))
lineCount = int(input("Wie viele Zeilen hat ein Regal?"))
depthCount = int(input("Welche Fachtiefe hat ein Regal?"))

# Erstellen einer SQLite-Datenbank und einer Verbindung dazu
engine = db.create_engine("sqlite:///warehousemanagement.db")
# ein DB-Verbindungsobjekt erzeugen
connection = engine.connect()

metadata = db.MetaData()

# Tabelle fuer die Artikelinformationen am Beispiel der Holzindustrie
articleInformation = db.Table("Articleinformation", metadata,
    db.Column("ArticleID", Integer, primary_key=True),
    db.Column("Designation", String, nullable=False),
    db.Column("Length", Integer, nullable=False),
    db.Column("Width", Integer, nullable=False),
    db.Column("Height", Integer, nullable=False),
    db.Column("WoodType", String, nullable=False)
)

# Tabelle fuer die Sperrgruende
blockingReason = db.Table("Blockingreason", metadata,
    db.Column("ID", Integer, primary_key=True, autoincrement=True),
    db.Column("Designation", String, nullable=False),
    db.Column("AppliesToArticle", Boolean, nullable=False),
    db.Column("AppliesToStorageBox", Boolean, nullable=False)
)

# Tabelle fuer die Positionen
position = db.Table("Position", metadata,
    db.Column("ID", Integer, primary_key=True, autoincrement=True),
    db.Column("Designation", String, nullable=False),
    db.Column("Available", Boolean, nullable=False),
    db.Column("Modificationtime", DateTime, nullable=False)
)

# Tabelle fuer die einzelnen Produktinstanzen
item = db.Table("Item", metadata,
    db.Column("ID", Integer, primary_key=True),
    db.Column("ArticleID", Integer, ForeignKey("Articleinformation.ArticleID"), nullable=False),
    db.Column("Order", Integer, nullable=False),
    db.Column("Amount", Integer, nullable=False),
    db.Column("Blocked", Boolean, nullable=False),
    db.Column("Blockingreason", Integer, ForeignKey("Blockingreason.ID"), nullable=True),
    db.Column("MarkedForOutbound", Boolean, nullable=False),
    db.Column("Productiontime", DateTime, nullable=False),
    db.Column("Storetime", DateTime, nullable=True),
    db.Column("Modificationtime", DateTime, nullable=False)
)

# Tabelle fuer die Uebersicht ueber den Lagerspiegel
storageplace = db.Table("Storageplace", metadata,
    db.Column("ID", Integer, primary_key=True),
    db.Column("Occupied", Boolean, nullable=False),
    db.Column("Blocked", Boolean, nullable=False),
    db.Column("Blockingreason", Integer, ForeignKey("Blockingreason.ID"), nullable=True),
    db.Column("ItemID", Integer, ForeignKey("Item.ID"), nullable=True),
    db.Column("UpdateToPlc", Boolean, nullable=False),
    db.Column("Modificationtime", DateTime, nullable=False)
)

# Tabelle fuer die Gesamtauftraege
totalJob = db.Table("StoreOutJob", metadata,
    db.Column("ID", Integer, primary_key=True, autoincrement=True),
    db.Column("TargetPositonID", Integer, ForeignKey("Position.ID"), nullable=False),
    db.Column("Article", Integer, ForeignKey("Articleinformation.ArticleID"), nullable=False),
    db.Column("Blockingreason", Integer, ForeignKey("Blockingreason.ID"), nullable=True),
    db.Column("RequestedAmount", Integer, nullable=False),
    db.Column("RemainingAmount", Integer, nullable=False),
    db.Column("Jobstate", String, nullable=False),
    db.Column("CreatedBy", String, nullable=False),
    db.Column("Creationtime", DateTime, nullable=False),
    db.Column("Modificationtime", DateTime, nullable=False)
)

# Tabelle fuer die Einzelauftraege
individualJob = db.Table("IndividualJob", metadata,
    db.Column("ID", Integer, primary_key=True, autoincrement=True),
    db.Column("Type", String, nullable=False),
    db.Column("StoreOutJobID", Integer, ForeignKey("StoreOutJob.ID"), nullable=True),
    db.Column("SourceStorageplaceID", Integer, ForeignKey("Storageplace.ID"), nullable=True),
    db.Column("SourcePositionID", Integer, ForeignKey("Position.ID"), nullable=True),
    db.Column("TargetStorageplaceID", Integer, ForeignKey("Storageplace.ID"), nullable=True),
    db.Column("TargetPositionID", Integer, ForeignKey("Position.ID"), nullable=True),
    db.Column("ItemID", Integer, ForeignKey("Item.ID"), nullable=False),
    db.Column("State", String, nullable=False),
    db.Column("Starttime", DateTime, nullable=True),
    db.Column("Endtime", DateTime, nullable=True),
    db.Column("CreatedBy", String, nullable=False),
    db.Column("Creationtime", DateTime, nullable=False),
    db.Column("Modificationtime", DateTime, nullable=False)
)

# Tabellen in der Datenbank erstellen
metadata.create_all(engine)

# eine Liste furr die Lagerplaetze erstellen
sql_query = db.insert(storageplace)
data_list = []

#Verschachtelter Algorithmus fue die Generierung der LagerplatzID
for shelf in range(shelfCount):                 # Regalsegmente
    for column in range(columnCount):           # Spalten
        for line in range(lineCount):           # Zeilen
            for depth in range(depthCount):     # Fachtiefe
                data_list.append({
                    "ID": int(f"{storageId:02}{(shelf+1):02}{(column+1):02}{(line+1):02}{depth+1}"),
                    "Occupied": False,
                    "Blocked": False,
                    "UpdateToPlc": False,
                    "Modificationtime": datetime.now()
                })
     
# Insert-Anweisung der Lagerplaetze 
with engine.begin() as connection:
    result = connection.execute(sql_query, data_list)