"""
setup.py — minimal.

TOUTES les métadonnées du paquet (nom, version, dépendances, extras, scripts,
package-data…) sont déclarées dans `pyproject.toml`, qui fait foi. Ce fichier ne
sert plus qu'à brancher le post-install optionnel (`vm.post_install`) lors d'une
installation depuis les sources (`pip install .` / `develop`). Ne pas y
redéclarer de métadonnées : setuptools émettrait « overwritten by pyproject.toml ».
"""
import sys
from setuptools import setup
from setuptools.command.install import install
from setuptools.command.develop import develop


def run_post_install():
    """Exécute le post-install optionnel (ignoré s'il échoue)."""
    try:
        import vm.post_install as pi
        pi.run_post_install()
    except Exception as e:
        print(f"  Post-install optionnel ignore: {e}")


class PostInstallCommand(install):
    def run(self):
        install.run(self)
        if "bdist_wheel" not in sys.argv:
            run_post_install()


class PostDevelopCommand(develop):
    def run(self):
        develop.run(self)
        run_post_install()


setup(
    cmdclass={
        "install": PostInstallCommand,
        "develop": PostDevelopCommand,
    },
)
