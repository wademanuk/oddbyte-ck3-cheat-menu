"""Power & Politics tests against the generated mod, independent of the native game."""
import json
import re
import unittest
from project_config import ROOT, MOD
from pdx_script import get, dump, walk
from test_ui_state import SelectionScript


class PowerToolsTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.script=SelectionScript()
  cls.guis=cls.script.guis
  cls.window=json.loads((ROOT/'tools/cheat_mod_metadata.json').read_text())['window']
  cls.gui=(MOD/'gui/twcm_window.gui').read_text()
  cls.labels={line.split(':0 ',1)[0].strip():json.loads(line.split(':0 ',1)[1]) for line in (MOD/'localization/english/twcm_l_english.yml').read_text(encoding='utf-8-sig').splitlines()[1:]}
  dispatcher=get(get(cls.guis['twcm_ui_confirm'],'effect'),'if')
  cls.bodies={cls.window['confirmation_ids'][get(get(e.value,'limit'),'var:twcm_ui_pending')]:get(e.value,'if') for e in dispatcher if e.key=='if' and get(get(e.value,'limit'),'var:twcm_ui_pending')}
 def setUp(self):
  self.script.scopes.clear()
  self.state=self.script.root.variables
  self.state.clear()
  self.state['twcm_ui_target']=self.script.root
 def record(self,k):
  self.state['twcm_latest']='flag:'+str(k)
  self.script.run(self.script.helpers['twcm_remember_effect'])
 def history(self):
  return [self.state['twcm_recent_'+str(i)] for i in range(1,11) if 'twcm_recent_'+str(i) in self.state]
 def valid(self,key):
  return dump(get(self.guis['twcm_editor_'+key],'is_valid'))
 def test_history_is_distinct_bounded_and_ordered(self):
  expected=[]
  for n in [*range(13),9,9,12,3,2,1]:
   self.record(n)
   item='flag:'+str(n)
   expected=([item]+[other for other in expected if other!=item])[:10]
   self.assertEqual(self.history(),expected)
   self.assertFalse(any(key.startswith('twcm_prev_') for key in self.state))
 def test_shortcuts_survive_history_clear_and_can_be_replaced(self):
  for i in range(10):self.record(i)
  for slot in range(1,4):
   self.script.click('twcm_bar_save_10_'+str(slot))
   self.script.click('twcm_bar_save_'+str(slot)+'_'+str(slot))
  self.script.click('twcm_clear_history')
  self.assertFalse(self.history())
  for slot in range(1,4):
   field='twcm_bar_'+str(slot)
   self.assertEqual(self.state[field],'flag:'+str(10-slot))
   self.script.click('twcm_bar_clear_'+str(slot))
   self.assertNotIn(field,self.state)
 def test_empty_shortcut_exits_compact_mode(self):
  self.script.click('twcm_compact')
  self.script.click('twcm_setup_bar')
  self.assertNotIn('twcm_compact',self.state)
  self.assertEqual(self.state['twcm_ui_page'],850)
 def test_reset_is_repeatable_and_restores_visibility(self):
  for expected in [True,False,True]:
   self.script.click('twcm_hud_hidden')
   self.script.click('twcm_reset_position')
   self.assertNotIn('twcm_hud_hidden',self.state)
   self.assertEqual('twcm_reset_position' in self.state,expected)
  self.assertIn("Not(IsGameViewOpen('decisions'))",self.gui)
 def test_replay_keys_have_labels_and_real_handlers(self):
  recorded={get(e.value,'value')[5:] for gui in self.guis.values() for e in walk(get(gui,'effect',[])) if e.key=='set_variable' and get(e.value,'name')=='twcm_latest'}
  self.assertTrue(set(self.window['editor']['actions'])<=recorded)
  for key in recorded:
   self.assertIn(key,self.guis)
   for prefix in ['twcm_repeat_','twcm_bar_hint_']:
    self.assertIn(prefix+key,self.labels)
  self.assertNotIn('twcm_ui_cancel',recorded)
  self.assertNotIn('twcm_ui_confirm',recorded)
  self.assertIn("GetScriptedGui(GetPlayer.MakeScope.Var('twcm_bar_1').GetFlagKey).IsValid",self.gui)
 def test_new_groups_are_reviewed(self):
  for group in ['schemes','factions','government','authority','gender','elections','currencies','clear_nickname','nicknames','regiments','armies','cleanup']:
   choices={key for key,data in self.window['editor']['actions'].items() if data['group']==group}
   self.assertTrue(choices,group)
   self.assertTrue(choices<=self.bodies.keys(),group)
 def test_war_and_artifact_lists_do_not_mix(self):
  for page,iterator in [(640,'every_character_war'),(840,'every_character_war'),(660,'every_character_artifact')]:
   actual=[e.key for e in walk(get(self.guis['twcm_editor_nav_'+str(page)],'effect')) if e.key.startswith('every_character_')]
   self.assertEqual(actual,[iterator])
 def test_reinforcements_bound_to_reviewed_war_and_capital(self):
  for count in (1000,5000,10000):
   key='army_'+str(count)
   self.assertIn('any_character_war',self.valid(key))
   self.assertIn('capital_province = root.var:twcm_editor_capital_province',self.valid(key))
   spawn=next(e.value for e in walk(self.bodies['twcm_editor_'+key]) if e.key=='spawn_army')
   self.assertEqual(get(spawn,'war'),'scope:twcm_editor_war')
   self.assertEqual(get(spawn,'levies'),str(count))
   self.assertEqual(get(spawn,'inheritable'),'no')
 def test_elections_require_selected_holder_and_protect_special_elections(self):
  for key in ['feudal','saxon','scandinavian','gaelic','clear']:
   valid=self.valid('elective_'+key)
   self.assertIn('holder = root.var:twcm_ui_target',valid)
   self.assertIn('can_title_have_law_general_trigger = yes',valid)
   if key!='clear':self.assertIn('has_title_law_flag = elective_succession_law',valid)
  self.assertIn('witenagemot_succession_enabled',self.valid('elective_feudal'))
 def test_preview_uses_live_recipient_and_frozen_amount(self):
  for key in self.window['editor']['actions']:
   if not key.startswith('twcm_editor_exact_'):continue
   copy=self.labels[key+'_review']
   self.assertIn('twcm_ui_pending_editor_number',copy)
   self.assertNotIn("Var('twcm_ui_target')",copy)
   self.assertIn('→',copy)
 def test_removal_protects_unrelated_effects(self):
  for key,data in self.window['editor']['actions'].items():
   if data['group']!='cleanup':continue
   for e in walk(self.bodies[key]):
    if e.key=='remove_hook':self.assertIn(get(e.value,'type'),['twcm_strong_hook','twcm_weak_hook'])
    if e.key in ['remove_trait','remove_artifact_modifier','remove_county_modifier','remove_province_modifier','remove_character_modifier']:
     self.assertTrue(e.value.startswith('twcm_'),e)
  self.assertIn('any_built_regular_district',self.valid('clear_capacity'))
  self.assertIn('has_queued_construction = no',self.valid('clear_capacity'))
 def test_nickname_keys_have_distinct_player_facing_text(self):
  names=[data['title'].casefold() for data in self.window['editor']['actions'].values() if data['group']=='nicknames']
  self.assertGreater(len(names),600)
  self.assertEqual(len(names),len(set(names)))
  self.assertFalse(any(re.search(r'[\[\]$#]',name) for name in names))
