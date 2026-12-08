package pt.nicolau.megalofobia;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Catálogo de pesquisas e receitas de fabricação (dados fixos do mod). */
public final class Catalogo {
	private Catalogo() {
	}

	/** Uma pesquisa: item do mundo → informação + receitas que desbloqueia. */
	public record Pesquisa(String item, int ticks, String info, List<String> desbloqueia) {
	}

	/** Ingrediente: id do item + quantidade. */
	public record Ing(String item, int n) {
	}

	/** Receita da mesa de fabricação. */
	public record Receita(String id, String resultado, int quantidade, List<Ing> ingredientes, List<String> requer) {
	}

	public static final Map<String, Pesquisa> PESQUISAS = new LinkedHashMap<>();
	public static final List<Receita> RECEITAS = new ArrayList<>();

	private static void p(String item, int segundos, String info, String... receitas) {
		PESQUISAS.put(item, new Pesquisa(item, segundos * 20, info, List.of(receitas)));
	}

	private static void r(String id, String resultado, int qtd, List<Ing> ing, String... requer) {
		RECEITAS.add(new Receita(id, resultado, qtd, ing, List.of(requer)));
	}

	private static Ing i(String item, int n) {
		return new Ing(item, n);
	}

	static {
		// comida (o planeta não tem animais)
		p("minecraft:sweet_berries", 6, "info.megalo.comestivel", "racao_campo");
		p("minecraft:glow_berries", 6, "info.megalo.comestivel", "racao_campo");
		p("minecraft:wheat_seeds", 8, "info.megalo.plantavel", "pao_proteico");
		p("minecraft:wheat", 6, "info.megalo.cultura", "pao_proteico");
		p("minecraft:kelp", 6, "info.megalo.comestivel_seco", "barra_algas");
		p("minecraft:carrot", 6, "info.megalo.plantavel", "racao_campo");
		p("minecraft:potato", 6, "info.megalo.plantavel", "pao_proteico");
		p("minecraft:moss_block", 8, "info.megalo.organico", "fertilizante");
		// materiais
		p("minecraft:iron_ingot", 10, "info.megalo.metal", "placa_liga");
		p("minecraft:copper_ingot", 10, "info.megalo.condutor", "circuito");
		p("minecraft:redstone", 10, "info.megalo.energia", "circuito");
		p("minecraft:amethyst_shard", 12, "info.megalo.cristal", "cristal_sonar");
		p("minecraft:prismarine_shard", 12, "info.megalo.pressao", "casco_pressurizado");
		p("megalo:circuito", 15, "info.megalo.tecnologia", "motor");

		r("racao_campo", "megalo:racao_campo", 2, List.of(i("minecraft:sweet_berries", 2), i("minecraft:wheat", 1)), "minecraft:sweet_berries");
		r("pao_proteico", "megalo:pao_proteico", 1, List.of(i("minecraft:wheat", 3), i("minecraft:kelp", 1)), "minecraft:wheat_seeds");
		r("barra_algas", "megalo:barra_algas", 2, List.of(i("minecraft:dried_kelp", 4)), "minecraft:kelp");
		r("fertilizante", "minecraft:bone_meal", 6, List.of(i("minecraft:moss_block", 1), i("minecraft:kelp", 2)), "minecraft:moss_block");
		r("placa_liga", "megalo:placa_liga", 2, List.of(i("minecraft:iron_ingot", 2), i("minecraft:copper_ingot", 1)), "minecraft:iron_ingot");
		r("circuito", "megalo:circuito", 1, List.of(i("minecraft:copper_ingot", 2), i("minecraft:redstone", 2)), "minecraft:copper_ingot", "minecraft:redstone");
		r("motor", "megalo:motor", 1, List.of(i("megalo:placa_liga", 2), i("megalo:circuito", 1), i("minecraft:piston", 1)), "megalo:circuito");
		r("cristal_sonar", "megalo:cristal_sonar", 1, List.of(i("minecraft:amethyst_shard", 4), i("megalo:circuito", 1)), "minecraft:amethyst_shard");
		r("casco_pressurizado", "megalo:casco_pressurizado", 1, List.of(i("minecraft:prismarine_shard", 4), i("megalo:placa_liga", 2)), "minecraft:prismarine_shard");
	}

	public static boolean desbloqueada(Receita r, List<String> pesquisado) {
		return pesquisado.containsAll(r.requer());
	}
}
