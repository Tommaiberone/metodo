"""Prove della pubblicazione automatica condivisa.

Eseguono gli script veri di .github/workflows/pubblica.yml su repo git finti, con un `gh` finto al posto di GitHub.
Avvio: python3 -m unittest discover -s prove   (serve PyYAML)
"""

import os
import stat
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

import yaml

RADICE = Path(__file__).resolve().parent.parent
WORKFLOW = yaml.safe_load((RADICE / ".github/workflows/pubblica.yml").read_text())

MTM_RIFIUTI = textwrap.dedent(
    """\
    same() { [ -n "$2" ] && [ "$2" = "$3" ] || refuse "$1"; }
    code() { git show "$1:frontend/android/app/build.gradle" | sed -nE 's/^ *versionCode +([0-9]+).*/\\1/p'; }
    same "versionCode cambiato o illeggibile" "$(code "$BASE")" "$(code HEAD)"
    """
)

GH_FINTO = textwrap.dedent(
    """\
    #!/usr/bin/env bash
    echo "$*" >> "$GH_LOG"
    case "$1 $2" in
      "workflow run") exit 0 ;;
      "run list") [ -n "${GH_NESSUNA_RUN:-}" ] || echo 4242 ;;
      "run watch") exit "${GH_ESITO:-0}" ;;
    esac
    """
)


def passo(job, nome):
    for step in WORKFLOW["jobs"][job]["steps"]:
        if step.get("name") == nome:
            return step["run"]
    raise KeyError(nome)


def sh(cmd, cwd, env=None, check=True):
    r = subprocess.run(["bash", "-c", cmd], cwd=cwd, env=env, capture_output=True, text=True)
    if check and r.returncode:
        raise AssertionError(f"{cmd}\n{r.stdout}\n{r.stderr}")
    return r


class Repo:
    """Un origin nudo, una copia di lavoro con main e un ramo della passata."""

    def __init__(self, base: Path):
        self.base = base
        self.origin = base / "origin.git"
        self.lavoro = base / "lavoro"
        self.temp = base / "temp"
        self.temp.mkdir()
        self.bin = base / "bin"
        self.bin.mkdir()
        gh = self.bin / "gh"
        gh.write_text(GH_FINTO)
        gh.chmod(gh.stat().st_mode | stat.S_IEXEC)
        self.gh_log = base / "gh.log"
        self.gh_log.touch()
        sh(f"git init -q --bare -b main {self.origin}", base)
        sh(f"git clone -q {self.origin} lavoro", base)
        self.scrivi(
            {
                "src/app.js": "uno\n",
                "tests/test_app.py": "ok\n",
                "progetti/gioco/test/a.test.mjs": "ok\n",
                "progetti/gioco/test/b.test.mjs": "ok\n",
                "docs/nota.md": "nota\n",
                "REGISTRO.md": "| Data |\n",
                "frontend/android/app/build.gradle": "    versionCode 10\n",
            }
        )
        self.git("add -A && git commit -qm inizio && git push -q origin main")

    def git(self, args, cwd=None):
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                   GIT_COMMITTER_EMAIL="t@t")
        return sh("git " + args, cwd or self.lavoro, env)

    def scrivi(self, files):
        for nome, testo in files.items():
            p = self.lavoro / nome
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(testo)

    def ramo(self, files=None, togli=(), ramo="routine/2026-12-20"):
        self.git(f"checkout -q -b {ramo} main")
        self.scrivi(files or {})
        for nome in togli:
            (self.lavoro / nome).unlink()
        self.git("add -A && git commit -qm 'lavoro [pubblica]' && git push -q origin HEAD")
        sha = self.git("rev-parse HEAD").stdout.strip()
        self.git("checkout -q main")
        return ramo, sha

    def avanza_main(self, files):
        self.git("checkout -q main && git pull -q origin main")
        self.scrivi(files)
        self.git("add -A && git commit -qm altro && git push -q origin main")

    def clona_job(self, nome, sha):
        cartella = self.base / nome
        sh(f"git clone -q {self.origin} {nome} && cd {nome} && git checkout -q {sha}", self.base)
        return cartella

    def env(self, sha, ramo, **altro):
        e = dict(os.environ)
        e.update(
            GITHUB_SHA=sha,
            GITHUB_OUTPUT=str(self.temp / "output"),
            RUNNER_TEMP=str(self.temp),
            PATH=f"{self.bin}:{e['PATH']}",
            GH_LOG=str(self.gh_log),
            RAMO=ramo,
            PRINCIPALE="main",
            GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
        )
        e.update({k: str(v) for k, v in altro.items()})
        return e

    def output(self):
        righe = (self.temp / "output").read_text().splitlines()
        return dict(r.split("=", 1) for r in righe if "=" in r)


# PyYAML legge la chiave on come True (YAML 1.1)
INGRESSI = {k: v.get("default", "") for k, v in WORKFLOW.get("on", WORKFLOW.get(True))["workflow_call"]["inputs"].items()}


class ProvaControlla(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.r = Repo(Path(self._tmp.name))

    def tearDown(self):
        self._tmp.cleanup()

    def controlla(self, files=None, togli=(), avanza=None, **ingressi):
        ramo, sha = self.r.ramo(files, togli)
        if avanza:
            self.r.avanza_main(avanza)
        job = self.r.clona_job("controlla", sha)
        i = {**INGRESSI, **ingressi}
        env = self.r.env(sha, ramo, PRINCIPALE=i["ramo-principale"], SOLO_DOCUMENTI=i["solo-documenti"])
        unione = sh(passo("controlla", "Unisce in prova al ramo principale"), job, env, check=False)
        if unione.returncode:
            return unione, None
        out = self.r.output()
        env.update(BASE=out["base"], PROTETTI=i["protetti"], AMMESSI=i["ammessi"], PROVE=i["prove"],
                   RIFIUTI_EXTRA=i["rifiuti-extra"])
        rifiuto = sh(passo("controlla", "Rifiuta ciò che richiede una persona"), job, env, check=False)
        return rifiuto, out

    def test_codice_normale_passa_e_va_pubblicato(self):
        r, out = self.controlla({"src/app.js": "due\n"})
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(out["pubblica"], "true")

    def test_solo_registro_e_documenti_non_si_pubblicano(self):
        r, out = self.controlla({"REGISTRO.md": "| Data |\n| riga |\n", "docs/nota.md": "altro\n"})
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(out["pubblica"], "false")

    def test_file_protetti_comuni_rifiutati(self):
        for nome in [".github/workflows/x.yml", "CLAUDE.md", "REGOLE-COMUNI.md", ".claude/a.md", "web/.env.prod",
                     "scripts/controlla.sh", "scripts/controlla.mjs"]:
            with self.subTest(nome=nome):
                self.tearDown()
                self.setUp()
                r, _ = self.controlla({nome: "x\n"})
                self.assertEqual(r.returncode, 1)
                self.assertIn("solo una persona", r.stdout)

    def test_protetti_del_repo(self):
        r, _ = self.controlla({"infra/main.tf": "x\n"}, protetti=r"^infra/|^package\.json$")
        self.assertEqual(r.returncode, 1)
        self.assertIn("infra/main.tf", r.stdout)

    def test_cartelle_ammesse(self):
        ammessi = r"^(progetti/|REGISTRO\.md$)"
        r, _ = self.controlla({"progetti/gioco/index.html": "x\n", "REGISTRO.md": "y\n"}, ammessi=ammessi)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.tearDown()
        self.setUp()
        r, _ = self.controlla({"scripts/controlla.mjs": "x\n"}, ammessi=ammessi)
        self.assertEqual(r.returncode, 1)
        self.assertIn("fuori dalle cartelle ammesse", r.stdout)

    def test_prove_cancellate(self):
        r, _ = self.controlla(togli=["tests/test_app.py"])
        self.assertEqual(r.returncode, 1)
        self.assertIn("Prove cancellate", r.stdout)

    def test_schema_di_prove_non_espanso_dalla_shell(self):
        r, _ = self.controlla(togli=["progetti/gioco/test/a.test.mjs"], prove="progetti/*/test/*")
        self.assertEqual(r.returncode, 1)
        self.assertIn("progetti/gioco/test/a.test.mjs", r.stdout)

    def test_prove_vuote_non_rifiuta_ogni_cancellazione(self):
        r, _ = self.controlla(togli=["docs/nota.md"], prove="")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_rifiuti_extra_versioncode(self):
        r, _ = self.controlla({"src/app.js": "due\n"}, **{"rifiuti-extra": MTM_RIFIUTI})
        self.assertEqual(r.returncode, 0, r.stdout)
        self.tearDown()
        self.setUp()
        r, _ = self.controlla({"frontend/android/app/build.gradle": "    versionCode 11\n"},
                              **{"rifiuti-extra": MTM_RIFIUTI})
        self.assertEqual(r.returncode, 1)
        self.assertIn("versionCode", r.stdout)

    def test_ramo_principale_avanzato_si_unisce_lo_stesso(self):
        r, out = self.controlla({"src/app.js": "due\n"}, avanza={"docs/altro.md": "x\n"})
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_conflitto_con_il_ramo_principale_ferma_tutto(self):
        r, out = self.controlla({"src/app.js": "due\n"}, avanza={"src/app.js": "tre\n"})
        self.assertIsNone(out)
        self.assertNotEqual(r.returncode, 0)

    def test_controllo_del_repo_che_fallisce_ferma(self):
        script = passo("controlla", "Controllo del repo")
        env = dict(os.environ, CONTROLLA="true\nfalse\necho non-arriva")
        r = sh(script, self.r.lavoro, env, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("non-arriva", r.stdout)


class ProvaPubblica(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.r = Repo(Path(self._tmp.name))
        self.ramo, self.sha = self.r.ramo({"src/app.js": "due\n"})
        self.base = self.r.git("rev-parse origin/main").stdout.strip()
        self.job = self.r.clona_job("pubblica", self.sha)

    def tearDown(self):
        self._tmp.cleanup()

    def env(self, **altro):
        return self.r.env(self.sha, self.ramo, BASE=self.base, DA_PUBBLICARE="true", WORKFLOW="deploy.yml",
                          PARAMETRI="-f publish_to_play_store=false", MESSAGGIO="passata, controlli superati",
                          **altro)

    def origin_main(self, formato="%s"):
        return sh(f"git --git-dir={self.r.origin} log --format='{formato}' main", self.r.base).stdout.split("\n")

    def unisci(self):
        r = sh(passo("pubblica", "Unisce al ramo principale"), self.job, self.env())
        return self.r.output()["sha"]

    def test_tutto_bene_unisce_pubblica_e_toglie_il_ramo(self):
        unito = self.unisci()
        self.assertIn(f"Unisce {self.ramo}: passata, controlli superati", self.origin_main()[0])
        sh(passo("pubblica", "Pubblica"), self.job, self.env(SHA=unito))
        log = self.r.gh_log.read_text()
        self.assertIn("workflow run deploy.yml --ref main -f publish_to_play_store=false", log)
        self.assertIn("run watch 4242", log)
        vivo = sh(passo("pubblica", "Controlla il sito vero"), self.job,
                  self.env(CONTROLLO=f"get file://{self.job}/src/app.js | grep -q due"), check=False)
        self.assertEqual(vivo.returncode, 0, vivo.stderr)
        sh(passo("pubblica", "Toglie il ramo già unito"), self.job, self.env())
        rami = sh(f"git --git-dir={self.r.origin} branch", self.r.base).stdout
        self.assertNotIn("routine/", rami)

    def test_ramo_principale_mosso_dopo_i_controlli_non_esce_nulla(self):
        self.r.avanza_main({"docs/altro.md": "x\n"})
        r = sh(passo("pubblica", "Unisce al ramo principale"), self.job, self.env(), check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn(self.ramo, "\n".join(self.origin_main()))

    def test_pubblicazione_fallita(self):
        unito = self.unisci()
        r = sh(passo("pubblica", "Pubblica"), self.job, self.env(SHA=unito, GH_ESITO=1), check=False)
        self.assertNotEqual(r.returncode, 0)

    def test_pubblicazione_mai_partita(self):
        unito = self.unisci()
        script = passo("pubblica", "Pubblica").replace("sleep 4", "sleep 0")
        r = sh(script, self.job, self.env(SHA=unito, GH_NESSUNA_RUN=1), check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("non è partita", r.stdout)

    def test_sito_che_non_risponde_fa_annullare(self):
        unito = self.unisci()
        vivo = sh(passo("pubblica", "Controlla il sito vero"), self.job,
                  self.env(CONTROLLO="false"), check=False)
        self.assertNotEqual(vivo.returncode, 0)
        indietro = sh(passo("pubblica", "Torna indietro se il sito non sta bene"), self.job,
                      self.env(UNITO=unito), check=False)
        self.assertEqual(indietro.returncode, 1)
        self.assertIn("Revert", self.origin_main()[0])
        contenuto = sh(f"git --git-dir={self.r.origin} show main:src/app.js", self.r.base).stdout
        self.assertEqual(contenuto, "uno\n")
        self.assertEqual(self.r.gh_log.read_text().count("workflow run deploy.yml"), 1)

    def test_pagina_grande_con_grep_che_si_ferma_presto_non_fallisce(self):
        grande = self.r.base / "grande.html"
        grande.write_text("<h1>Ciao</h1>\n" + "x" * 2_000_000 + "\n")
        vivo = sh(passo("pubblica", "Controlla il sito vero"), self.job,
                  self.env(CONTROLLO=f"get file://{grande} | grep -q '<h1'"), check=False)
        self.assertEqual(vivo.returncode, 0, vivo.stderr + vivo.stdout)

    def test_trova(self):
        pagina = self.r.base / "pagina.html"
        pagina.write_text('<meta name="smartchess-build">\n')
        ok = sh(passo("pubblica", "Controlla il sito vero"), self.job,
                self.env(CONTROLLO=f"trova file://{pagina} 'name=\"smartchess-build\"'"), check=False)
        self.assertEqual(ok.returncode, 0, ok.stderr + ok.stdout)
        manca = sh(passo("pubblica", "Controlla il sito vero"), self.job,
                   self.env(CONTROLLO=f"trova file://{pagina} 'class=\"kpi'"), check=False)
        self.assertNotEqual(manca.returncode, 0)
        self.assertIn("Manca", manca.stdout)

    def test_dom_e_get_sono_disponibili(self):
        vivo = sh(passo("pubblica", "Controlla il sito vero"), self.job,
                  self.env(CONTROLLO="type get dom trova trova_dom > /dev/null"), check=False)
        self.assertEqual(vivo.returncode, 0, vivo.stderr)


if __name__ == "__main__":
    unittest.main()
