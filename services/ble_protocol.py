def braille_to_18pin_packets(braille_bits: list[str]) -> list[list[int]]:
    packets = []
    cell = []

    for bits in braille_bits:
        for b in bits:
            cell.append(int(b))
            if len(cell) == 18:
                packets.append(cell)
                cell = []

    if cell:
        while len(cell) < 18:
            cell.append(0)
        packets.append(cell)

    return packets
