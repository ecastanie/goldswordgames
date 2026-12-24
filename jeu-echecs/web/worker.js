/* Calculs de l'ordinateur (réflexion des bots), hors de la page pour ne pas figer l'écran. */
"use strict";
importScripts("fichiers.js");
importScripts(PYODIDE + "pyodide.js");
const pret = (async () => {
  const py = await loadPyodide({ indexURL: PYODIDE });
  await installer(py, CALCUL, "../");
  return py.runPython("import bots, plateforme; plateforme.executer");
})();
onmessage = async ({ data: { id, envoi } }) => {
  try { postMessage({ id, resultat: (await pret)(envoi) }); }
  catch (e) { postMessage({ id, erreur: String(e) }); }
};
