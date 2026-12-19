"""Power & Politics. Append actions after the existing editors. Review IDs are versioned."""
from editor_catalog import definitions

power_pages = {780:'Schemes', 790:'Factions', 800:'Government', 810:'Authority and inheritance',
               820:'Special resources', 830:'Nicknames', 840:'Armies and regiment size',
               850:'Recent actions', 860:'Window settings', 870:'Title elections'}

# Incoming schemes belong to the attacker. Only advance the subject's OWN personal schemes.
for key, caption, iterator, condition, effect, explanation in [
 ('expose', 'Expose hostile schemes', 'targeting_scheme', 'is_scheme_category = hostile is_scheme_exposed = no',
  'expose_scheme = yes', 'Reveals hidden hostile schemes to the selected defender. The schemes can continue.'),
 ('murder', 'Stop murder attempts', 'targeting_scheme', 'scheme_type = murder',
  'end_scheme = yes', 'Ends current murder schemes against this character. Other hostile schemes continue.'),
 ('personal', 'Advance personal schemes by 50', 'scheme', 'is_scheme_category = personal',
  'add_scheme_progress = 50', 'Adds 50 progress to each personal scheme this character runs. Success is still decided by CK3.'),
]:
 single('scheme_'+key,caption,'every_'+iterator+' = { limit = { '+condition+' } '+effect+' }',
        'any_'+iterator+' = { '+condition+' }',group='schemes',help_text=explanation)

peaceful = 'faction_is_at_war = no'
for key,caption,condition,effect,help_text in [
 ('reset','Reset faction discontent',peaceful+' faction_discontent > 0',
  'add_faction_discontent = { value = faction_discontent multiply = -1 }',
  'Resets discontent to zero in factions against this ruler. Members stay and discontent can rise again.'),
 ('disband','Disband factions against this ruler',peaceful,'destroy_faction = yes',
  'Disbands all factions opposing this ruler that have not gone to war. New factions can form.'),
]:
 single('faction_'+key,caption,'every_targeting_faction = { limit = { '+condition+' } '+effect+' }',
        'any_targeting_faction = { '+condition+' }',group='factions',help_text=help_text)
member_filter=peaceful+' any_faction_member = { this = scope:twcm_other }'
editor_action('faction_leave','Remove Other from opposing factions',
 'scope:twcm_target = { every_targeting_faction = { limit = { '+member_filter+' } save_scope_as = twcm_faction scope:twcm_other = { leave_faction = scope:twcm_faction } } }',
 pair+' scope:twcm_target = { any_targeting_faction = { '+member_filter+' } }',group='factions',
 help_text='Other leaves every faction against Selected that has not gone to war. A faction can dissolve if its last member leaves.')

# Avoid converting special rulers (e.g. holy orders, landless characters and governors).
ordinary = 'OR = { has_government = feudal_government has_government = clan_government has_government = tribal_government has_government = wanua_government }'
independent = 'is_landed = yes is_independent_ruler = yes is_at_war = no is_imprisoned = no exists = house exists = capital_province '
for govt,caption,extra,requirement in [
 ('feudal','Feudal','',''),('clan','Clan','',''),('tribal','Tribal','',''),
 ('wanua','Wanua','has_tgp_dlc_trigger = yes',' Requires All Under Heaven.'),
 ('administrative','Administrative','has_ep3_dlc_trigger = yes highest_held_title_tier >= tier_kingdom is_house_head = yes',
  ' Requires Roads to Power and a house head of king rank or higher. May convert the capital and create an estate.'),
]:
 effect='change_government = '+govt+'_government'
 if govt=='administrative':
  effect='save_scope_value_as = { name = has_selected_a_government value = flag:administrative } change_to_administrative_effect = yes clear_saved_scope = has_selected_a_government'
 single('government_'+govt,'Adopt '+caption+' government',effect,
        independent+ordinary+' NOT = { has_government = '+govt+'_government } '+extra,group='government',
        help_text='Requires a free, independent feudal, clan, tribal or Wanua ruler at peace.'+requirement+
        ' Laws, contracts, succession and valid holdings can change. Save first.')
single('government_restore','Leave Administrative government','convert_to_feudalism_from_administrative_effect = yes',
       independent+'has_government = administrative_government has_ep3_dlc_trigger = yes highest_held_title_tier >= tier_kingdom',
       group='government',help_text='Use CK3’s conversion to feudal or clan rule. Estates and vassal governments can change across the realm. Requires a free, independent administrative king or emperor at peace with Roads to Power. Save first.')

for family in ['crown','tribal']:
 for level in range(4):
  law = family+'_authority_'+str(level)
  single('law_'+law, family.title()+' authority '+str(level+1)+' — '+catalog['name'](law),
         'add_realm_law_skip_effects = '+law,
         'is_landed = yes realm_law_use_'+family+'_authority = yes should_synchronize_liege_law = no NOT = { has_realm_law = '+law+' }',
         group='authority',help_text='Sets level '+str(level+1)+' for a ruler using '+family+' authority. Bypasses costs and cooldowns. Cannot override a liege’s synchronised law.')
for gender in ['male_only','male_preference','equal','female_preference','female_only']:
 law=gender+'_law'
 single('law_'+gender,'Inheritance — '+gender.replace('_',' ').capitalize(),
        'add_realm_law_skip_effects = '+law, 'is_landed = yes '+ordinary+' NOT = { has_realm_law = '+law+' }',
        group='gender',help_text='Changes who can inherit across a feudal, clan, tribal or Wanua realm. Check the heir after applying. Title laws can override this and CK3 may restore incompatible laws.')

# Use the existing picker, with a fresh ownership check both before and during review.
elective = ['feudal','scandinavian','saxon','gaelic']
election_laws = [kind+'_elective_succession_law' for kind in elective]
chosen_title = ('exists = scope:twcm_editor_title exists = scope:twcm_editor_title_owner '
 'scope:twcm_editor_title_owner = scope:twcm_target scope:twcm_target = { is_landed = yes '+ordinary+' } '
 'scope:twcm_editor_title = { holder = scope:twcm_target can_title_have_law_general_trigger = yes is_landless_type_title = no is_noble_family_title = no } ')
known_elections='OR = { '+' '.join('has_title_law = '+law for law in election_laws)+' }'
for kind,law in zip(elective,election_laws):
 qualifier='tier >= tier_kingdom' if kind=='saxon' else 'tier >= tier_duchy'
 if kind=='feudal': qualifier+=' holder = { has_government = feudal_government culture = { NOR = { has_cultural_parameter = witenagemot_succession_enabled has_cultural_parameter = scandinavian_elective_enabled has_cultural_parameter = tribal_elective_enabled } } }'
 editor_action('elective_'+kind,'Set '+kind.title()+' Elective',
  'scope:twcm_editor_title = { add_title_law = '+law+' }',
  chosen_title+'scope:twcm_editor_title = { '+qualifier+' NOT = { has_title_law = '+law+' } OR = { NOT = { has_title_law_flag = elective_succession_law } '+known_elections+' } }',
  group='elections',help_text='Changes succession for '+title_text+' only. Selected must still hold this '+('kingdom or empire' if kind=='saxon' else 'duchy or higher title')+'. '+('Requires feudal rule without a special Saxon, Scandinavian or tribal election tradition. ' if kind=='feudal' else '')+'Bypasses costs and cultural unlocks. Replaces an existing standard election.')
editor_action('elective_clear','Remove standard election law',
 'scope:twcm_editor_title = { '+' '.join('if = { limit = { has_title_law = '+law+' } remove_title_law = '+law+' }' for law in election_laws)+' }',
 chosen_title+'scope:twcm_editor_title = { '+known_elections+' }',group='elections',
 help_text='Removes Feudal, Scandinavian, Saxon or Gaelic Elective from '+title_text+'. Check the resulting heir. Requires Selected to hold this title.')

for key,caption,condition,action_name,amounts,requirement in [
 ('influence','influence','government_has_flag = government_has_influence','change_influence',(100,1000),'a government using influence'),
 ('treasury','treasury funds','has_treasury = yes','add_treasury',(1000,10000),'a treasury'),
 ('grandeur','court grandeur','has_ep1_dlc_trigger = yes has_royal_court = yes court_grandeur_current < 100','change_current_court_grandeur',(10,100),'Royal Court and a court below maximum grandeur'),
 ('provisions','provisions','exists = domicile domicile = { domicile_uses_provisions = yes provisions < max_provisions }','change_provisions',(100,1000),'a camp with space for provisions'),
 ('herd','herd','government_has_flag = government_has_herd exists = domicile domicile = { herd < max_herd }','change_herd',(100,1000),'a herd below its limit'),
 ('merit','merit','government_has_flag = government_has_merit','change_merit',(100,1000),'a government using merit'),
]:
 for amount in amounts:
  effect=action_name+' = '+str(amount)
  if key=='grandeur': effect='set_current_court_grandeur = { value = court_grandeur_current add = '+str(amount)+' max = 100 }'
  if key in ['herd','provisions']: effect='domicile = { '+effect+' }'
  single('currency_'+key+'_'+str(amount),'Add '+format(amount,',')+' '+caption,effect,condition,group='currencies',
         help_text='Adds '+format(amount,',')+' '+caption+' to the selected character. Requires '+requirement+'. Normal limits apply.')

# Only offer nicknames with a self-contained English display name. Context-dependent
# names can refer to a particular event, battle, dead rival or realm that no longer exists.
single('nickname_clear','Remove current nickname','remove_nickname = yes','has_any_nickname = yes',
       group='clear_nickname',help_text='Removes this character’s current nickname. It will not restore a previous one.')
nicknames={}
for nick in sorted(definitions(GAME/'common/nicknames')):
 raw=catalog['names'].get(nick,'')
 if not nick.startswith('nick_') or not raw or any(c in raw for c in '[]$#\\'): continue
 nicknames.setdefault(raw.casefold(),(nick,raw))
for nick,caption in sorted(nicknames.values(),key=lambda item:item[1].casefold()):
 single('nickname_'+nick,'Nickname — '+caption,'give_nickname = '+nick,'NOT = { has_nickname = '+nick+' }',
        group='nicknames',help_text='Gives this character the nickname “'+caption+'”. Replaces their current nickname.')

# CK3 checks culture, innovations and special unlocks in its own recruitment trigger.
unit_catalog=definitions(GAME/'common/men_at_arms_types')
for unit in sorted(unit_catalog,key=catalog['name']):
 if unit in ['light_footmen','bowmen','onager'] or unit.startswith('maa_'): continue
 caption=catalog['name'](unit)
 if get(unit_catalog[unit],'special_recruit_only')=='yes' or unit=='varangian_guards':
  # Order and title-only troops have no normal personal recruitment path.
  # Grant one regiment of each, without converting an order or touching a title.
  single('regiment_'+unit,'Special — '+caption,
         'create_maa_regiment = { type = '+unit+' size = 1 check_can_recruit = no }',
         regiment_slot+' NOT = { any_maa_regiment = { is_personal_maa_regiment = yes is_maa_type = '+unit+' } }',
         group='regiments',help_text='Adds one special personal regiment of '+caption+'. Bypasses recruitment restrictions. Requires a free slot and no personal regiment of this type. Normal upkeep applies.')
  continue
 single('regiment_'+unit,'Create '+caption,'create_maa_regiment = { type = '+unit+' size = 1 check_can_recruit = yes }',
        regiment_slot+' can_create_maa = '+unit,group='regiments',
        help_text='Creates one size-1 regiment of '+caption+' for free. Requires a free slot and access to the unit. Normal upkeep applies.')
upgradeable='is_personal_maa_regiment = yes is_regular_maa_regiment = yes is_maa_in_combat = no can_upgrade_maa = yes'
single('army_expand','Increase eligible regiments by one size',
       'every_maa_regiment = { limit = { '+upgradeable+' } change_maa_regiment_size = { size = 1 reinforce = yes } }',
       'is_landed = yes any_maa_regiment = { '+upgradeable+' }',group='armies',
       help_text='Adds one size with soldiers to each upgradeable personal regiment outside combat. Excludes hired and event troops. Upkeep rises.')
for troops in [1000,5000,10000]:
 name_key=label('twcm_reinforcement_'+str(troops),'Oddbyte reinforcements')
 editor_action('army_'+str(troops),'Raise '+format(troops,',')+' soldiers for this war',
  'scope:twcm_target = { spawn_army = { location = scope:twcm_editor_capital_province war = scope:twcm_editor_war levies = '+str(troops)+' inheritable = no name = '+name_key+' } }',
  'exists = scope:twcm_editor_capital_province exists = scope:twcm_editor_war scope:twcm_target = { is_landed = yes capital_province = scope:twcm_editor_capital_province any_character_war = { this = scope:twcm_editor_war } }',
  group='armies',help_text='Raises temporary troops at [GetPlayer.MakeScope.Var(\'twcm_editor_capital_province\').Province.GetName] for '+war_text+'. Choose a current war first. Troops leave when it ends and are not inherited.')

# Remove only Oddbyte-marked effects. Never strip vanilla hooks, artifact traits or buildings.
single('clear_character_boosts','Remove all character boosts',
       ' '.join('remove_character_modifier = twcm_'+name for name in ['near_instant_construction','health_boost','high_fertility','low_fertility'])+
       ' '+' '.join('remove_trait = twcm_super_'+name for name in ['character','governor','commander','all'])+' force_character_skill_recalculation = yes',
       'OR = { '+' '.join(entry['trigger'].removeprefix('scope:twcm_target = { ').removesuffix(' }') for entry in active_boosts)+' }',
       group='cleanup',help_text='Removes all four Oddbyte preset traits and temporary health, fertility and construction bonuses on Selected. Native traits and permanent changes stay.')
single('clear_popular','Remove county opinion boosts',
 'every_held_title = { limit = { tier = tier_county has_county_modifier = twcm_popular_support } remove_county_modifier = twcm_popular_support }',
 'any_held_title = { tier = tier_county has_county_modifier = twcm_popular_support }',group='cleanup',
 help_text='Removes Oddbyte popular support in counties personally held by Selected. Vassal counties stay unchanged.')
mods=['twcm_editor_artifact_'+tier for tier in ['basic','fine','great','best']]
has_craft='OR = { '+' '.join('has_artifact_modifier = '+m for m in mods)+' }'
single('clear_craft','Remove artifact bonuses',
 'every_character_artifact = { limit = { '+has_craft+' } '+' '.join('remove_artifact_modifier = '+m for m in mods)+' }',
 'any_character_artifact = { '+has_craft+' }',group='cleanup',
 help_text='Removes Oddbyte craftsmanship bonuses from all artifacts owned by Selected. Items, rarity and native bonuses stay.')
editor_action('clear_hooks','Remove Oddbyte hooks on Other',
 'scope:twcm_target = { remove_hook = { target = scope:twcm_other type = twcm_weak_hook } remove_hook = { target = scope:twcm_other type = twcm_strong_hook } }',
 pair+' scope:twcm_target = { has_hook = scope:twcm_other }',group='cleanup',
 help_text='Clears only Oddbyte hooks held by Selected on Other. If the hook comes from CK3 it stays.')
editor_action('clear_opinion','Remove Other’s opinion adjustment',
 'scope:twcm_other = { remove_opinion = { modifier = twcm_cheat_opinion target = scope:twcm_target } }',
 pair+' scope:twcm_other = { has_opinion_modifier = { modifier = twcm_cheat_opinion target = scope:twcm_target } }',
 group='cleanup',help_text='Clears only Oddbyte’s change to Other’s opinion of Selected.')
# Only release extra slots on holdings with no regular districts to displace.
empty_slot='has_province_modifier = twcm_extra_building_slot has_ongoing_holding_construction = no NOT = { any_built_regular_district = { always = yes } }'
single('clear_capacity','Remove unused district bonuses',
 'every_directly_owned_province = { limit = { '+empty_slot+' } while = { count = 7 limit = { has_province_modifier = twcm_extra_building_slot } remove_province_modifier = twcm_extra_building_slot } }',
 'has_queued_construction = no any_directly_owned_province = { '+empty_slot+' }',group='cleanup',
 help_text='Clears Oddbyte slot bonuses only on personal holdings with no regular districts. Finish queued construction first. Developed holdings stay unchanged.')

# In exact-value reviews compare the original recipient's live value with the saved input.
pending_char="GetPlayer.MakeScope.Var('twcm_ui_pending_target').Char"
pending_amount=number_text.replace('twcm_editor_number','twcm_ui_pending_editor_number')
for field,getter in [('gold','GetGold'),('piety','GetPiety'),('prestige','GetPrestige'),('age','GetAge'),
                     ('renown','GetDynasty.GetPrestige'),('dread',"MakeScope.ScriptValue('twcm_editor_dread_value')")]:
 k='twcm_editor_exact_'+field+'_review'
 loc[k]=loc[k].replace('\n\n','\n\nBefore  ['+pending_char+'.'+getter+'|0]     →     After  '+pending_amount+'\n\n',1)
for skill in skills:
 k='twcm_editor_exact_'+skill+'_review'
 loc[k]=loc[k].replace('\n\n',"\n\nCurrent total  ["+pending_char+".MakeScope.ScriptValue('twcm_total_"+skill+"')|0]     →     New base  "+pending_amount+"\n\n",1)
write('common/script_values/twcm_power_values.txt','twcm_power_size = { value = province_size_level }\n'+''.join('twcm_total_'+stat+' = { value = '+stat+' }\n' for stat in skills))
k='twcm_editor_exact_development_review'
loc[k]=loc[k].replace('\n\n',"\n\nBefore  [GetPlayer.MakeScope.Var('twcm_ui_pending_editor_capital_province').Province.MakeScope.ScriptValue('twcm_power_size')|0]     →     After  "+pending_amount+"\n\n",1)
