execute if predicate megalo:input/combo_passo unless entity @s[tag=mg_combo] unless predicate megalo:a_conduzir run function megalo:passo/alternar
execute if predicate megalo:input/combo_passo run return run tag @s add mg_combo
tag @s remove mg_combo
