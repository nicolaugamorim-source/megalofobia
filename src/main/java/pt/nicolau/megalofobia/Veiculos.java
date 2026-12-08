package pt.nicolau.megalofobia;

import java.util.List;

/** Custos da mesa de veículos (fabrico, cores e melhorias). */
public final class Veiculos {
	private Veiculos() {
	}

	public static final String[] CORES = {"white", "light_gray", "gray", "black", "brown", "red", "orange", "yellow",
			"lime", "green", "cyan", "light_blue", "blue", "purple", "magenta", "pink"};
	public static final int[] RGB = {0xF9FFFE, 0x9D9D97, 0x474F52, 0x1D1D21, 0x835432, 0xB02E26, 0xF9801D, 0xFED83D,
			0x80C71F, 0x5E7C16, 0x169C9C, 0x3AB3DA, 0x3C44AA, 0x8932B8, 0xC74EBD, 0xF38BAA};

	public static final String[] MELHORIAS = {"motor", "blindagem", "suspensao"};
	public static final int NIVEL_MAX = 3;

	public static final List<Catalogo.Ing> CUSTO_CARRO = List.of(new Catalogo.Ing("megalo:placa_liga", 6),
			new Catalogo.Ing("megalo:motor", 1), new Catalogo.Ing("megalo:circuito", 1));
	public static final List<Catalogo.Ing> CUSTO_SUBMARINO = List.of(new Catalogo.Ing("megalo:placa_liga", 6),
			new Catalogo.Ing("megalo:motor", 1), new Catalogo.Ing("megalo:casco_pressurizado", 2), new Catalogo.Ing("minecraft:glass", 4));

	public static List<Catalogo.Ing> custoMelhoria(int m) {
		return switch (m) {
			case 0 -> List.of(new Catalogo.Ing("megalo:motor", 1));
			case 1 -> List.of(new Catalogo.Ing("megalo:placa_liga", 4));
			default -> List.of(new Catalogo.Ing("megalo:placa_liga", 2), new Catalogo.Ing("megalo:circuito", 1));
		};
	}

	public static int indiceCor(String cor) {
		for (int i = 0; i < CORES.length; i++) {
			if (CORES[i].equals(cor)) {
				return i;
			}
		}
		return 11;
	}
}
