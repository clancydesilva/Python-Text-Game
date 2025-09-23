from gaming import Hero, Monster
from index import skillIndex
from random import choice

#heroTemp = Hero("", "", "", 0, 0, {}, {})
hero1 = Hero("Carlos", "Mage", 30, 120, ["1","2"], {"mpPotions":9, "hpPotions":14, "runeStone":3, "scroll":4, "dagger":1})
#hero2 = Hero("", "", "", 0, 0, {}, {})
mon2 = Monster("", "Goblin", 50, 20, ["3"], {})
#mon1 = Monster("Fungus", 100, 20, {"Spore Spread":2, "Osmosis":2, "Fungus Spread":3}, {})

print(f"A battle has started!! Your skills: {hero1.getSkills()}")
hero1BP = hero1.calcBattlePower()
mon2BP = mon2.calcBattlePower()
if hero1BP > mon2BP:
    while mon2.health > 0:
        attack = input("Choose your attack (enter number): ")
        attackName = skillIndex[attack]
        dmgDealt = hero1.skills[hero1.getSkills()]
        print (f"You used {attackName} and dealt {dmgDealt} damage")
        mon2.health -= dmgDealt
        print(f"{mon2.name}'s current health is: {mon2.health}")
        if mon2.health <= 0:
            print ("You won.")
            break
        skillNames = list(mon2.skills.keys())
        skill = choice(skillNames)
        dmgTaken = mon2.skills[skill]
        print ("%s used %s." % (mon2.name, skill))
        print ("You took %d damage." % dmgTaken)
        hero1.health -= dmgTaken
        print ("Your current health is: %d" % hero1.health)
        if hero1.health <= 0:
            print ("You died")
            break