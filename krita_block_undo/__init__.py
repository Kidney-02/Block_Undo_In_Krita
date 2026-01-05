from krita import Krita
from .krita_block_undo import *

Krita.instance().addExtension(UndoDisableExtension(Krita.instance()))