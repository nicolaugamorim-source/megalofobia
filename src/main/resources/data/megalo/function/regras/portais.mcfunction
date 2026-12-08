execute store result score #p mg_tmp run fill ~-6 ~-6 ~-6 ~6 ~6 ~6 air replace minecraft:nether_portal
execute if score #p mg_tmp matches 1.. run title @s actionbar {translate:"msg.megalo.portal",color:"dark_purple"}
execute if score #p mg_tmp matches 1.. run playsound minecraft:block.fire.extinguish master @s ~ ~ ~ 1 0.6
fill ~-6 ~-6 ~-6 ~6 ~6 ~6 air replace minecraft:end_portal
fill ~-6 ~-6 ~-6 ~6 ~6 ~6 air replace minecraft:end_gateway
