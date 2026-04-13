"""
Script to inject Latin America-themed situation puzzle stories into the database.
Run this once to populate the database with English-language stories.

Usage: python -m haiguitangAgent.sql_tool.inject_la_stories
  (from the haiguitang/ directory)
"""

import sqlite3
import os

# Use the same DB path as the rest of the project
DB_PATH = os.environ.get("DB_PATH", "haiguitangAgent/sql_tool/turtle_soup.db")

stories = [
    {
        "keywords": "gold, conquistador, tears, Columbian Exchange",
        "story": "Story: Explorers find a village full of gold deep in the jungle. They celebrate — they are rich beyond imagination. But their leader weeps, because he knows none of them will ever go home alive. Truth: The explorers are Spanish conquistadors who have unknowingly carried smallpox into the indigenous village. The leader, a priest who has seen plagues in Europe, weeps because he knows the disease they brought will devastate the native population — and the ensuing conflict will kill many of his own men too. This reflects the Columbian Exchange, where European diseases wiped out up to 90% of some indigenous populations."
    },
    {
        "keywords": "sacrifice, pyramid, Aztec, sun",
        "story": "Story: Every morning, the most honored man in the city climbs the great pyramid. The people cheer for him. He has the finest food, the most beautiful clothes, and everyone treats him like a god. Yet he is the unluckiest person in the city. Truth: In Aztec culture, a chosen sacrificial victim was treated as the living embodiment of the god Tezcatlipoca for an entire year. He was given every luxury — feasts, fine garments, even wives. But at the end of the year, he would climb the Great Pyramid of Tenochtitlan and be ritually sacrificed, his heart offered to the sun. The honor was also a death sentence."
    },
    {
        "keywords": "Borges, library, blind, Argentina, irony",
        "story": "Story: A man who has loved books his entire life is appointed director of his nation's greatest library — hundreds of thousands of volumes, all his. He calls it 'God's splendid irony.' He will spend the rest of his career surrounded by more books than almost anyone on earth, yet he can never read a single page. Truth: Jorge Luis Borges, Argentina's most celebrated writer, was appointed Director of the National Library of Argentina in 1955. By that time, a hereditary condition had left him nearly completely blind. He wrote: 'I speak of God's splendid irony in granting me at once 800,000 books and darkness.' He served as director for 18 years, dictating his own works to assistants while presiding over a literary treasure he could no longer see."
    },
    {
        "keywords": "mothers, plaza, disappear, Argentina, dictatorship",
        "story": "Story: Every Thursday for over forty years, a group of women walk slowly in a circle around a city plaza. They wear white scarves on their heads. Armed soldiers watch them but cannot arrest them. What they are searching for can never be returned, yet they refuse to stop walking. Truth: The Mothers of the Plaza de Mayo in Buenos Aires have marched every Thursday since April 30, 1977, demanding answers about their children who were 'disappeared' by Argentina's military dictatorship (1976–1983). Up to 30,000 people were kidnapped, tortured, and killed by the regime. The mothers walked in circles because police would order anyone 'gathering' to disperse — but could not arrest people who were simply 'walking.' Their white headscarves represent their children's diapers, a symbol of the babies and young people who were taken from them."
    },
    {
        "keywords": "rubber, slavery, opera house, Amazon",
        "story": "Story: In the middle of the world's largest rainforest, someone builds a grand European opera house. The finest singers from Italy perform there. Within a few decades, the opera house is abandoned, and the industry that built it has collapsed entirely. Truth: This is the Teatro Amazonas in Manaus, Brazil, built during the Amazon Rubber Boom (1879-1912). Rubber barons grew fabulously wealthy by exploiting indigenous and migrant workers in brutal conditions. The boom collapsed when Henry Wickham smuggled rubber tree seeds to British colonies in Southeast Asia, where plantations undercut Amazon prices. The opera house became a monument to a vanished fortune."
    },
    {
        "keywords": "Machu Picchu, lost city, discovery, Inca",
        "story": "Story: A famous explorer announces to the world that he has 'discovered' a magnificent lost city high in the clouds. He becomes a celebrity. But the city was never truly lost — and the real people who led him there are completely forgotten. Truth: In 1911, Hiram Bingham was led to Machu Picchu by local farmer Melchor Arteaga and a young boy named Pablito Alvarez. Local Quechua families had been farming on the terraces for years. Bingham claimed credit for the 'discovery,' became famous, and even removed thousands of artifacts to Yale University. The local guides who actually knew the site were erased from the story for decades."
    },
    {
        "keywords": "silver, mountain, Potosí, death",
        "story": "Story: A mountain makes a country on the other side of the ocean the richest in the world. But the mountain itself becomes the deadliest place on earth — it is said that you could build a bridge of bones from its peak to the foreign capital. Truth: Cerro Rico in Potosí, Bolivia was the largest silver deposit ever found. From the 1540s onward, Spain forced millions of indigenous people and enslaved Africans to work the mines under the brutal mita labor system. An estimated 8 million people died in the mines over three centuries. The silver funded Spain's empire and European wars, while Potosí became a byword for deadly exploitation."
    },
    {
        "keywords": "Maya, calendar, collapse, drought",
        "story": "Story: One of the most advanced civilizations in the world builds cities with populations larger than most European capitals. They map the stars, predict eclipses, and invent a number system with zero. Then, over a century, their greatest cities are abandoned to the jungle — and no enemy conquered them. Truth: The Classic Maya Collapse (c. 800-1000 CE) saw major cities like Tikal and Calakmul abandoned. While warfare and political instability played roles, recent paleoclimate research shows a series of severe droughts (confirmed by cave stalagmite and lake sediment data) likely caused agricultural failure. The Maya didn't vanish — millions of descendants live today — but their great urban centers fell to environmental catastrophe."
    },
    {
        "keywords": "potato, famine, Andes, Europe",
        "story": "Story: A humble root vegetable from the mountains of South America eventually saves millions of lives in Europe. Centuries later, dependence on that same vegetable kills over a million people in a single country. Truth: The potato, domesticated by Andean peoples over 7,000 years ago, was brought to Europe after the Spanish conquest. It became a staple crop that dramatically increased food production and population growth across Europe. However, Ireland's extreme dependence on a single potato variety led to the Great Famine (1845-1852) when potato blight struck, killing over a million people and forcing another million to emigrate. A food that once saved Europe became its downfall when biodiversity was ignored."
    },
    {
        "keywords": "Macondo, insomnia, memory, García Márquez, novel",
        "story": "Story: A town is struck by a strange plague. No one bleeds, no one is in pain, and no one dies from it — yet the townspeople are terrified. They begin desperately writing labels on everything around them: 'This is a cow. It gives milk. Milk is boiled with coffee to make coffee with milk.' Why are they labeling things everyone already knows? Truth: This is from One Hundred Years of Solitude (1967) by Colombian Nobel laureate Gabriel García Márquez, widely considered the greatest Latin American novel ever written. The fictional town of Macondo is struck by an insomnia plague that gradually erases all memory. The townspeople label every object with its name and function to fight the forgetting. García Márquez used this episode as a metaphor for how Latin America's indigenous history and colonial past were systematically erased — a continent labeling its own identity to keep it from disappearing."
    },
    {
        "keywords": "revolution, independence, liberator, South America",
        "story": "Story: A wealthy young man from a powerful family travels to Europe and makes a solemn vow on a hilltop. He returns home and spends the next twenty years fighting. He frees five countries. In the end, the people he liberated turn against him, and he dies poor and heartbroken in exile. Truth: Simón Bolívar, born into one of Venezuela's richest families, swore on Rome's Monte Sacro in 1805 to liberate South America from Spanish rule. He led independence movements across Venezuela, Colombia, Ecuador, Peru, and Bolivia. But his dream of a unified Gran Colombia collapsed due to regional rivalries and political infighting. Betrayed by former allies, he resigned the presidency and died of tuberculosis in 1830 in Santa Marta, Colombia, saying 'All who served the revolution have plowed the sea.'"
    },
    {
        "keywords": "chocolate, currency, Maya, bitter",
        "story": "Story: A drink so valuable it is used as money. Emperors drink it, but it tastes nothing like what people associate with it today. Soldiers are paid with it, and counterfeiters try to fake it. Truth: Cacao beans were used as currency throughout Mesoamerica by the Maya and Aztec civilizations. The drink made from cacao — xocolātl — was bitter, spicy, and often mixed with chili peppers, not sugar. It was reserved for elites and warriors. Counterfeiters would hollow out cacao beans and fill them with mud. When the Spanish encountered it, they found it unpalatable until they added sugar, transforming it into the sweet chocolate we know today."
    },
    {
        "keywords": "Rivera, mural, Rockefeller, Mexico, destroyed, art",
        "story": "Story: A wealthy American businessman commissions a famous foreign painter to create a mural in his new building. When the mural is nearly finished, the businessman is so horrified that he orders it destroyed. But destroying it makes the artwork far more famous than it ever would have been if he had left it alone. Truth: In 1933, Nelson Rockefeller commissioned Mexican muralist Diego Rivera to paint 'Man at the Crossroads' in the lobby of 30 Rockefeller Plaza in New York City. Rivera included a portrait of Vladimir Lenin in the mural. Rockefeller demanded it be removed; Rivera refused. Rivera was paid in full and dismissed, and the nearly completed mural was chipped off the wall in February 1934. The controversy made international headlines and turned the mural into a cause célèbre. Rivera recreated an even larger version — 'Man, Controller of the Universe' — at the Palacio de Bellas Artes in Mexico City, where it still hangs today. Rockefeller's act of destruction immortalized exactly what he tried to erase."
    },
    {
        "keywords": "Neruda, funeral, poet, Chile, coup, resistance",
        "story": "Story: A poet dies in his bed just twelve days after soldiers seize power in his country. The new dictator permits the funeral, expecting no trouble — the man is dead, after all, and gatherings are banned. But the dead poet starts something the dictator cannot stop. Truth: Pablo Neruda, Chile's Nobel Prize-winning poet, died on September 23, 1973 — twelve days after Augusto Pinochet's military coup overthrew President Salvador Allende. When Neruda's funeral procession passed through the streets of Santiago on September 25, thousands joined despite soldiers lining every block. Mourners began chanting Neruda's poetry and political slogans — the first public act of resistance against the new regime. The dictatorship would last 17 years, but the funeral proved that opposition had begun from the very first week. Recent forensic analysis has also raised the possibility that Neruda was poisoned by the regime rather than dying of natural causes."
    },
    {
        "keywords": "quipu, knots, Inca, writing",
        "story": "Story: A messenger arrives at the capital carrying nothing but a bundle of colored strings with knots tied in them. The emperor examines the strings carefully and immediately mobilizes his army, sends food supplies to a distant province, and orders the arrest of a corrupt governor. All this information came from the strings. Truth: The Inca used quipu — an elaborate system of knotted, colored cotton or camelid fiber strings — to record and communicate information across their vast empire. Different knot types represented numbers (using a base-10 system), while string colors and positions encoded categories of information. Chasqui runners carried quipu across the road network. Modern researchers have decoded the numerical aspects but believe some quipu may have encoded narrative information too, making them a unique non-written 'writing' system."
    },
]


def inject_stories():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Ensure the table exists
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS turtle_soup_stories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            keywords TEXT NOT NULL,
            story TEXT NOT NULL
        )
    """)

    insert_query = "INSERT INTO turtle_soup_stories (keywords, story) VALUES (?, ?)"

    count = 0
    for s in stories:
        # Check if a story with the same keywords already exists (avoid duplicates)
        cursor.execute(
            "SELECT id FROM turtle_soup_stories WHERE keywords = ?",
            (s["keywords"],)
        )
        if cursor.fetchone() is None:
            cursor.execute(insert_query, (s["keywords"], s["story"]))
            count += 1
            print(f"  Inserted: {s['keywords'][:50]}...")

    conn.commit()
    conn.close()
    print(f"\nDone! Inserted {count} new Latin America stories into {DB_PATH}")


if __name__ == "__main__":
    inject_stories()
