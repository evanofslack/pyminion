"""
Cards that gain a card still resolve when the supply has nothing suitable left:
the player does as much as possible and gains nothing.

"""

import pytest

from pyminion.bots.optimized_bot import OptimizedBot
from pyminion.expansions.base import artisan, copper, gold, market, mine, remodel, silver, smithy, workshop
from pyminion.game import Game
from pyminion.human import Human


def empty_supply(game: Game, keep: tuple[str, ...] = ()) -> None:
    """Empty every pile of the supply except the named ones."""
    for pile in game.supply.piles:
        if pile.name not in keep:
            pile.cards.clear()


def test_workshop_nothing_to_gain(bot: OptimizedBot, game: Game):
    """
    with no card costing up to 4 left, playing workshop should gain nothing

    """
    empty_supply(game)
    bot.hand.add(workshop)

    bot.play(workshop, game)

    assert len(bot.discard_pile) == 0


def test_artisan_nothing_to_gain_still_topdecks(bot: OptimizedBot, game: Game):
    """
    with nothing to gain, playing artisan should still put a card from hand onto the deck

    """
    empty_supply(game)
    bot.hand.add(artisan)
    bot.hand.add(copper)
    deck_size = len(bot.deck)

    bot.play(artisan, game)

    assert len(bot.hand) == 0
    assert len(bot.deck) == deck_size + 1
    assert bot.deck.cards[-1] is copper


def test_artisan_nothing_to_gain_and_empty_hand(bot: OptimizedBot, game: Game):
    """
    with nothing to gain and an empty hand, playing artisan should do nothing

    """
    empty_supply(game)
    bot.hand.add(artisan)
    deck_size = len(bot.deck)

    bot.play(artisan, game)

    assert len(bot.deck) == deck_size


def test_remodel_nothing_to_gain_still_trashes(bot: OptimizedBot, game: Game):
    """
    with nothing to gain, playing remodel should still trash the chosen card

    """
    empty_supply(game)
    bot.hand.add(remodel)
    bot.hand.add(copper)
    bot.hand.add(gold)

    bot.play(remodel, game)

    assert game.trash.cards == [copper]
    assert bot.hand.cards == [gold]
    assert len(bot.discard_pile) == 0


def test_mine_nothing_to_gain_still_trashes(human: Human, game: Game, monkeypatch):
    """
    with no treasure to gain, playing mine should still trash the treasure the player chose

    """
    empty_supply(game)
    human.hand.add(mine)
    human.hand.add(gold)
    monkeypatch.setattr("builtins.input", lambda _: "gold")

    human.play(mine, game)

    assert game.trash.cards == [gold]
    assert len(human.hand) == 0


def test_bot_mine_keeps_treasure_when_nothing_to_gain(bot: OptimizedBot, game: Game):
    """
    with no treasure to gain, the bot should not trash a treasure with mine

    """
    empty_supply(game)
    bot.hand.add(mine)
    bot.hand.add(gold)

    bot.play(mine, game)

    assert len(game.trash) == 0
    assert bot.hand.cards == [gold]


def test_bot_mine_trashes_treasure_it_can_replace(bot: OptimizedBot, game: Game):
    """
    with only gold left to gain, the bot should trash a silver rather than a copper with mine

    """
    empty_supply(game, keep=("Gold",))
    bot.hand.add(mine)
    bot.hand.add(copper)
    bot.hand.add(silver)

    bot.play(mine, game)

    assert game.trash.cards == [silver]
    assert sorted(card.name for card in bot.hand.cards) == ["Copper", "Gold"]


@pytest.mark.kingdom_cards([smithy])
def test_bot_workshop_with_empty_silver_pile(bot: OptimizedBot, game: Game):
    """
    with an empty silver pile, the bot should gain the most expensive card workshop allows

    """
    empty_supply(game, keep=("Copper", "Estate", "Province", "Smithy", "Gold"))
    bot.hand.add(workshop)

    bot.play(workshop, game)

    assert bot.discard_pile.cards == [smithy]


@pytest.mark.kingdom_cards([market])
def test_bot_artisan_with_empty_silver_pile(bot: OptimizedBot, game: Game):
    """
    with an empty silver pile, the bot should gain the most expensive card artisan allows

    """
    empty_supply(game, keep=("Copper", "Province", "Market"))
    bot.hand.add(artisan)
    deck_size = len(bot.deck)

    bot.play(artisan, game)

    # the gained card went to the hand and was then put onto the deck
    assert len(bot.hand) == 0
    assert len(bot.deck) == deck_size + 1
    assert bot.deck.cards[-1] is market
