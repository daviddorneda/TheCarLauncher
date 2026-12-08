EC = '/entertainmentcontrol'
def U(svc, res, id_): return f'rudi:{svc}$/{res}/{id_}'
def ref(svc, res, id_, name='x'): return {'id': id_, 'uri': U(svc, res, id_), 'name': name}
SRC_FM = {'id': 'src_fm', 'uri': U(EC,'sources','src_fm'), 'name': 'FM', 'type': 'FM', 'sourceState': 'ACTIVE',
          'relatedGroupType': 'TUNER', 'relatedTargetType': 'MAIN', 'player': ref('/radio','tuners','tuner_main','Tuner')}
SRC_USB = {'id': 'src_usb', 'uri': U(EC,'sources','src_usb'), 'name': 'USB', 'type': 'USB', 'sourceState': 'ACTIVE',
           'relatedGroupType': 'MEDIA', 'relatedTargetType': 'MAIN'}
GROUPS = [
 {'id': 'grp_tuner', 'uri': U(EC,'groups','grp_tuner'), 'name': 'Tuner', 'type': 'TUNER', 'relatedTargetType': 'MAIN', 'activeSource': SRC_FM},
 {'id': 'grp_media', 'uri': U(EC,'groups','grp_media'), 'name': 'Media', 'type': 'MEDIA', 'relatedTargetType': 'MAIN', 'activeSource': SRC_USB},
]
SOURCES = [SRC_FM, SRC_USB]
TARGETS = [{'id': 'tgt_main', 'uri': U(EC,'targets','tgt_main'), 'name': 'Main', 'type': 'MAIN'}]
def page(items): return {'total': len(items), 'totalPages': 1, 'data': items}
def pick(lst, ident): return lst if ident is None else next((x for x in lst if x['id'] == ident), None)
OVERRIDES = {
 (EC,'groups'): lambda b,i: pick(GROUPS,i),
 (EC,'sources'): lambda b,i: pick(SOURCES,i),
 (EC,'targets'): lambda b,i: pick(TARGETS,i),
}
