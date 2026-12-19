"""Record only executed actions, not navigation, modal opens or cancellations."""
# Store a trusted GUI key, never a text query, target or executable body. A shortcut always
# runs the original GUI, so current requirements and confirmation handling are identical.
recent_fields=['twcm_recent_'+str(i) for i in range(1,11)]
bar_fields=['twcm_bar_'+str(i) for i in range(1,4)]
history=['twcm_remember_effect = {']
# Move the chosen action to the front. If already present, shift only up to its old slot.
for i,field in enumerate(recent_fields[:-1]):
 history.append('if = { limit = { has_variable = '+field+' NOT = { var:'+field+' = var:twcm_latest } }')
 history.append('set_variable = { name = twcm_prev_'+str(i)+' value = var:'+field+' }')
for i in reversed(range(9)):
 history.append('set_variable = { name = '+recent_fields[i+1]+' value = var:twcm_prev_'+str(i)+' } remove_variable = twcm_prev_'+str(i)+' }')
history+=['set_variable = { name = twcm_recent_1 value = var:twcm_latest } remove_variable = twcm_latest','}']
write('common/scripted_effects/twcm_history.txt','\n'.join(history)+'\n')
for slot,field in enumerate(bar_fields,1):
 sgui('twcm_bar_clear_'+str(slot),'remove_variable = '+field,trigger='has_variable = '+field)
 for index,source in enumerate(recent_fields,1):
  sgui('twcm_bar_save_'+str(index)+'_'+str(slot),'set_variable = { name = '+field+' value = var:'+source+' }',trigger='has_variable = '+source)
sgui('twcm_clear_history',' '.join('remove_variable = '+f for f in recent_fields))
for field in ['compact','hud_hidden','reset_position']:
 ident='twcm_'+field
 sgui(ident,'if = { limit = { has_variable = '+ident+' } remove_variable = '+ident+' } else = { set_variable = { name = '+ident+' value = 1 } }'+(' remove_variable = twcm_hud_hidden' if field=='reset_position' else ''),require_subject=False)

sgui('twcm_setup_bar','remove_variable = twcm_compact set_variable = { name = twcm_ui_page value = 850 }',require_subject=False)
