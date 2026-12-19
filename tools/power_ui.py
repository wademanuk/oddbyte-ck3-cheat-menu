"""Additional pages and controls shared between full and compact mode."""
add_page(780,power_pages[780],editor_note('schemes','Incoming schemes target Selected. Personal schemes are the ones Selected is running. These actions affect every matching scheme.',80)+group_rows('schemes'))
add_page(790,power_pages[790],editor_note('factions','Select the ruler being challenged. Set a faction member as Other to remove just that person. Factions already fighting a war are skipped.',80)+group_rows('factions')+link(640,'Wars and truces'))
add_page(800,power_pages[800],editor_note('government','Make a separate save first. Government changes can affect succession, vassals, holdings and contracts. Hover over a choice to see its requirements.',90)+group_rows('government')+link(810,'Authority and inheritance'))
add_page(810,power_pages[810],link(770,'Realm succession')+link(870,'Title elections')+editor_note('authority','Set authority for the selected ruler or change who inherits across the realm. Check your heir after changing a law.',70)+group_rows('authority')+group_rows('gender'))
add_page(820,power_pages[820],editor_note('currencies','These resources depend on the selected character’s government, court or camp. Hover for requirements. Normal caps apply.',70)+group_rows('currencies'))
add_page(830,power_pages[830],editor_note('nick','Pick a nickname to replace the current one. Use the letters to find words like GREAT or WISE.',56)+group_rows('clear_nickname')+search_box('twcm_nick_filter')+''.join(action_row(e,search=True,query='twcm_nick_filter') for e in editor_groups['nicknames']))
label('twcm_no_war','No war selected')
add_page(840,power_pages[840],editor_note('armies','Upgrade personal regiments or choose a current war below to raise a temporary army at the capital. Refresh after switching characters.',70)+action_row(editor_groups['armies'][0])+link(760,'Create men-at-arms')+button('army_refresh','twcm_editor_refresh','twcm_editor_refresh_wars')+choice_list('wars')+textline("[SelectLocalization(GetPlayer.MakeScope.Var('twcm_editor_war').IsSet,'twcm_editor_war_selected','twcm_no_war')]",h=42)+''.join(action_row(e) for e in editor_groups['armies'][1:]))
add_page(870,power_pages[870],editor_note('elections','Select the ruler, then right-click that same ruler and choose Cheat Menu: Edit a Title. Pick a duchy or higher title. Changes apply only to that title.',90)+textline('twcm_editor_chosen_title',h=42)+group_rows('elections')+link(810,'Authority and inheritance'))

# Reuse the native GUI itself from a saved action key. The full description stays
# available on hover even when the bar needs a short caption.
for entry in all_entries:
 full=loc[entry['key']]
 short=entry['title'].split(' — ')[-1] if entry['group']=='classic' else entry['title']
 if entry['group']=='quick' and entry['id']!='twcm_ui_clear_stress':
  short=full
 short=short.replace(' chosen amount','').replace(' to chosen number','').replace('Nickname — ','')
 label('twcm_repeat_'+entry['id'],full)
 label('twcm_bar_hint_'+entry['id'],short if entry['group']=='quick' or len(short)<=19 else short[:18].rstrip()+'…')

def is_set(field):
 return "GetPlayer.MakeScope.Var('"+field+"').IsSet"

def repeat(field,x,y,width,short=False):
 key="GetPlayer.MakeScope.Var('"+field+"').GetFlagKey"
 gui_ref='GetScriptedGui('+key+')'
 caption="Localize(Concatenate('twcm_"+('bar_hint' if short else 'repeat')+"_',"+key+"))"
 hint="Localize(Concatenate('twcm_repeat_',"+key+"))"
 return f'''button_standard = {{
 name = "repeat_{field}" position = {{ {x} {y} }} size = {{ {width} 34 }}
 text = "[{caption}]" tooltip = "[Select_CString({gui_ref}.IsValid({gui_context}),{hint},{gui_ref}.IsValidTooltip({gui_context}))]"
 enabled = "[{gui_ref}.IsValid({gui_context})]" onclick = "[{gui_ref}.Execute({gui_context})]"
 }}
'''

def bar(width,y):
 out=''
 for slot,field in enumerate(bar_fields,1):
  x=22+(width+8)*(slot-1)
  out+=f'''widget = {{ position = {{ {x} {y} }} size = {{ {width} 34 }} visible = "[{is_set(field)}]" {repeat(field,0,0,width,True)} }}
 widget = {{ position = {{ {x} {y} }} size = {{ {width} 34 }} visible = "[Not({is_set(field)})]" {button('empty_'+field,label('twcm_empty_'+field,'+ Quick '+str(slot)),'twcm_setup_bar',0,0,width,34,tooltip=label('twcm_empty_help','Open Recent actions to assign a shortcut.'))} }}
'''
 return out

recent=editor_note('recent','Repeat a recent action using the current characters, amounts and choices. Click 1, 2 or 3 to put it on the top bar. New actions appear here after you use them.',88)
recent+='widget = { size = { 610 42 } '
for index in range(1,4):
 recent+=button('clear_bar_'+str(index),label('twcm_clear_bar_'+str(index),'Clear Quick '+str(index)),'twcm_bar_clear_'+str(index),(index-1)*201,0,193,34)
recent+='}\n'
recent+='widget = { size = { 610 50 } visible = "[Not('+is_set(recent_fields[0])+')]" '+editor_note('no_recent','Use a cheat first, then come back to assign it.',45)+' }\n'
for i,field in enumerate(recent_fields,1):
 recent+='widget = { size = { 610 38 } visible = "['+is_set(field)+']" '+repeat(field,0,0,431)
 for slot in range(1,4):
  recent+=button('assign_'+str(i)+'_'+str(slot),'twcm_editor_digit_label_'+str(slot),'twcm_bar_save_'+str(i)+'_'+str(slot),440+(slot-1)*55,0,49,34,tooltip=label('twcm_slot_save_'+str(slot),'Replace Quick '+str(slot)+' with this action.'))
 recent+='}\n'
add_page(850,power_pages[850],recent+button('history_clear',label('twcm_history_clear','Clear recent actions'),'twcm_clear_history'))
label('twcm_hide_button','Hide Cheats button')
label('twcm_show_button','Show Cheats button')
label('twcm_compact_label','Compact')
label('twcm_full_label','Full menu')
label('twcm_recent_label','Recent')
label('twcm_settings_label','Settings')
toggle="[SelectLocalization("+is_set('twcm_hud_hidden')+",'twcm_show_button','twcm_hide_button')]"
settings=editor_note('settings','If the button is hidden, open Decisions → Open Cheat Menu. Reset also shows the button again. These settings belong to your current ruler.',80)
settings+=button('hide_hud',toggle,'twcm_hud_hidden')+button('reset_hud',label('twcm_reset_hud','Reset Cheats button position'),'twcm_reset_position')
settings+=button('to_compact','twcm_compact_label','twcm_compact')+link(850,'Set up quick actions')
add_page(860,power_pages[860],settings)

compact=is_set('twcm_compact')
def portraits(span):
 out=''
 for index,(actor,caption,name) in enumerate([(subject,'twcm_ui_actor_label','twcm_ui_selected_name'),(other,'twcm_ui_other_label','twcm_ui_other_name')]):
  x=20+index*span
  out+=f'''portrait_head_tiny = {{ datacontext = "[{actor}]" position = {{ {x+4} 54 }} size = {{ 52 52 }} }}
 {textline(caption,x+66,51,span-79,14,22)}
 {textline(name,x+66,74,span-79,17,30)}
'''
 return out

full_header=textline('twcm_ui_title',24,10,470,25,38)+portraits(422)+bar(176,112)
for index,(key,caption,action) in enumerate([('select_self','twcm_ui_me_label','twcm_ui_self'),('legacy_menu','twcm_ui_legacy_label','twcm_ui_legacy'),('settings','twcm_settings_label','twcm_editor_nav_860'),('close_window','twcm_ui_close_label','twcm_ui_close')]):
 full_header+=button(key,caption,action,453+index*104,13,100,32)
full_header+=button('recent','twcm_recent_label','twcm_editor_nav_850',574,112,138,34)+button('compact','twcm_compact_label','twcm_compact',718,112,148,34)
mini=textline(label('twcm_mini_title','Oddbyte'),22,12,190,24,34)+portraits(270)+bar(172,114)
mini+=button('mini_self','twcm_ui_me_label','twcm_ui_self',216,13,104,32)+button('expand','twcm_full_label','twcm_compact',328,13,120,32)+button('mini_close','twcm_ui_close_label','twcm_ui_close',456,13,100,32)
for i,(resource,getter) in enumerate([('gold','GetGold'),('prestige','GetPrestige'),('piety','GetPiety'),('renown','GetDynasty.GetPrestige')]):
 y=163+i*46
 mini+=textline('twcm_ui_resource_'+resource,24,y,164)+textline(f'[{subject}.{getter}|0]',196,y,167,19)
 for j,sign in enumerate(['minus','plus']):
  key='twcm_ui_'+resource+'_'+sign
  mini+=button('mini_'+resource+sign,'twcm_ui_'+sign,key,385+88*j,y,82,34,tooltip=key+'_tip')
mini+=textline('twcm_ui_step',24,353,180)
for i,amount in enumerate([100,1000,10000,100000]):
 mini+=button('mini_step_'+str(amount),'twcm_ui_step_label_'+str(amount),'twcm_ui_step_'+str(amount),22+135*i,388,128,34,down=f"[EqualTo_CFixedPoint({resource_step},'(CFixedPoint){amount}')]")
mini+=button('mini_stress','twcm_stress','twcm_ui_clear_stress',22,434,533,34)
