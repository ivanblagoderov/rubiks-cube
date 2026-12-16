from rubik.cube import FACES, SOLVED, apply_move, apply_moves, invert_move, random_scramble, sticker_place


def test_single_move():
    assert apply_move(SOLVED, "U") == "UUUUUUUUU" "BBBRRRRRR" "RRRFFFFFF" "DDDDDDDDD" "FFFLLLLLL" "LLLBBBBBB"
    assert apply_move(SOLVED, "R") == "UUFUUFUUF" "RRRRRRRRR" "FFDFFDFFD" "DDBDDBDDB" "LLLLLLLLL" "UBBUBBUBB"
    assert apply_move(SOLVED, "F") == "UUUUUULLL" "URRURRURR" "FFFFFFFFF" "RRRDDDDDD" "LLDLLDLLD" "BBBBBBBBB"


def test_example():
    cube = "DRLUUBFBRBLURRLRUBLRDDFDLFUFUFFDBRDUBRUFLLFDDBFLUBLRBD"     # пример из документации коцембы
    assert apply_moves(cube, "D2 R' D' F2 B D R2 D2 R' F2 D' F2 U' B2 L2 U2 D R2 U") == SOLVED


def test_four_turns():
    for face in FACES:
        assert apply_moves(SOLVED, [face] * 4) == SOLVED
        assert apply_moves(SOLVED, [face + "2"] * 2) == SOLVED


def test_inverse_move():
    state = apply_moves(SOLVED, "R U F' D2 L B")
    for face in FACES:
        for move in (face, face + "'", face + "2"):
            assert apply_move(apply_move(state, move), invert_move(move)) == state


def test_pifpaf():
    assert apply_moves(SOLVED, ["R", "U", "R'", "U'"] * 6) == SOLVED


def test_connst_value():
    state = apply_moves(SOLVED, random_scramble(50))
    assert all(state.count(face) == 9 for face in FACES)


def test_unique_position():
    places = [sticker_place(i) for i in range(54)]
    assert len(set(places)) == 54
