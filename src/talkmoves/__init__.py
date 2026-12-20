"""TalkMoves: öğretmen konuşma hamlesi ile öğrenci yanıtı arasındaki ilişki.

Paket katmanları (bağımlılık yönü yukarıdan aşağıya):

    cli  ->  pipeline  ->  analysis / evaluation / reporting
                       ->  models  ->  features  ->  conditions
                       ->  data (loading, cleaning, groups, pairs, split)
                       ->  config, labels
"""

__version__ = "1.0.0"
