// Les semaines du dépôt que les tests d'avant la saison de 28 jours utilisent : celles qui ont une Grand Final.
// Depuis le 04/12/2026 (programme/Saison_28_jours_plan.md), une semaine peut n'avoir ni demi-finale ni finale (semaines
// 1 à 3 d'une saison de 28 jours) : les tests écrits pour la semaine du lundi au dimanche travaillent sur les autres.
const fs=require('fs'), path=require('path');
// le calendrier, pas le texte : "ai_bowl" est aussi une clé des cotes (futures) d'une semaine de saison sans finale
exports.avecFinale=(dir,w)=>{ try{ return (JSON.parse(fs.readFileSync(path.join(dir,w,'week.json'),'utf8')).schedule||[]).some(g=>g.phase==='ai_bowl'); }catch(e){ return false; } };
