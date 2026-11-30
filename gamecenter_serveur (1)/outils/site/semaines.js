// Les semaines du dépôt que les tests d'avant la saison de 28 jours utilisent : celles qui ont une Grand Final.
// Depuis le 04/12/2026 (programme/Saison_28_jours_plan.md), une semaine peut n'avoir ni demi-finale ni finale (semaines
// 1 à 3 d'une saison de 28 jours) : les tests écrits pour la semaine du lundi au dimanche travaillent sur les autres.
const fs=require('fs'), path=require('path');
exports.avecFinale=(dir,w)=>{ try{ return fs.readFileSync(path.join(dir,w,'week.json'),'utf8').includes('"ai_bowl"'); }catch(e){ return false; } };
