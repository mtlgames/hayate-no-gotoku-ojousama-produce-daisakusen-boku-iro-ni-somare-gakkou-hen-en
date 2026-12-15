-- HuneX task dispatcher and the built-in script player (mode 11).
local rd, wr = memory.readdword, memory.writedword
local function reg(i) return memory.getregister("arm9.r" .. i) end
local main, task, shift
-- Mode, then touches relative to the task becoming active.
local SCENES = {
  tutorial={2},
  title={7},
  heroine={8},
  save={9},
  load={10},
  config={14},
  room={15},
  coordinate={16},
  status={17},
  appeal={19},
  town={21},
  dress_shop={22},
  item_shop={23},
  rental={24},
  contest_intro={27},
  versus={28},
  audience={29},
  mayonbee={34},
  yukiji={35},
  penguin={36},
  road_fighter={37},
  heayan={38},
  butler={39},
  password={40},
  name={41},
  produce={42},
  credits={46},
  save_alt={47},
  bonus={53},
  sound={54},
  voice={55},
  music={56},
  gallery={57},
  arcade={58},
  new_character={59},
  network={60},
  data_select={61},
  data_management={62},
  data_get={63},
  data_list={64},
  data_send={65},
  data_receive={66},
  download={67},
  storage={68},
  error={69},
  venue={70},
  menu={7,"t128,96"},
  campus={21,"t18,168"},
  schedule={42,"t218,24","t218,24"},
  confirm={42,"t218,24","t218,24","t76,162"},
  training={42,"t218,24","t218,24","t76,162","-","t68,142"},
  dress_buy={22,"t18,168"},
  item_buy={23,"t134,71","t18,168"},
  rent={24,"t18,168"},
  artwork={57,"t18,168"},
  music_play={56,"t53,66"},
  battle={27},
  performance={29,stage=6},
  results={29,stage=17,score=0x98},
  loss={29,stage=17,score=0xb0},
  ending={46,card=37},
  the_end={46,card=38},
  moves={19,"t18,168"},
  save_confirm={9,"t18,168"},
  keyboard={41,"t180,14","t19,138"},
  room_actions={15},
}
-- A direct jump into the command task leaves the rival's assets uninitialized.
-- Select Maria in the first contest and let the game load the venue and rivals.
for i=1,22 do
  local tap="t18,168"
  if i==7 or i==8 then tap="t135,96" end
  if i==14 or i==15 then tap="t48,130" end
  table.insert(SCENES.battle,tap)
end
if SCENE=="battle" then
  L.on_exec(0x020bd788,function()
    local child=reg(0)
    -- End the audience presentation through its own fade-out and cleanup.
    if rd(child+32)==2 then
      wr(child+52,0)
      wr(child+32,9)
      L.log("AUDIENCE_EXIT")
    end
  end)
end
for i=1,9 do SCENES["venue_"..(i+1)]={70,venue=i} end
for i=0,17 do SCENES["move_"..i]={29,stage=6,move=i} end
for _,name in ipairs({"mayonbee","yukiji","penguin","road_fighter","heayan","butler"}) do
  SCENES[name.."_play"]={SCENES[name][1],"t75,92"}
end
local scene = SCENES[SCENE]
local mode = MODE or (scene and scene[1]) or 11
local event = EVENT
local warped, last = false, nil
local function event_id(target)
  for i=1,282 do
    local p = rd(0x0211b5fc+4*i)
    local name = ""
    for j=0,15 do
      local b = memory.readbyte(p+j)
      if b == 0 then break end
      name = name .. string.char(b)
    end
    if name:lower() == target then return i end
  end
  error("Unknown event " .. tostring(target))
end

L.on_exec(0x02023428, function()
  if not main then
    shift = rd(0x02009d20)-0x0214f420
    main, task = 0x02213d98+shift, 0x0224d52c+shift
  end
  if not warped and reg(0)==main and rd(main+4)==7 and rd(main+8)==0 then
    if mode == 11 and not event then event = event_id(SCENE) end
    wr(main+4, mode)
    wr(main+20, mode)
    local data = rd(0x0214049c)
    if mode==55 or mode==57 or mode==8 then
      wr(data+0xc20,0x1fff)
      for i=0,11 do memory.writebyte(data+0xc28+i,1) end
      for i=0,31 do memory.writebyte(data+0xc34+i,255) end
    elseif mode==70 and scene and scene.venue then
      memory.writeword(data+0x74,7*(scene.venue+1))
    elseif SCENE=="campus" then
      wr(data+0x98,0x80000)
    elseif mode==16 then
      for i=0,80 do memory.writebyte(data+0x744+i,1) end
    elseif mode==19 then
      for i=0,53 do memory.writeword(data+0x5a8+i*4,0) end
      for i=0,4 do memory.writebyte(data+0xfc+i,i) end
    end
    warped = true
    L.log("WARP " .. tostring(SCENE) .. " frame " .. L.frame)
  end
end)
local queued, switched, pinned
L.on_frame(function(n)
  if not warped then return end
  local active = rd(main+4)==mode and rd(main+32)==task
  if active and not switched and scene then
    if scene.stage and rd(task+32)==9 then
      if scene.score then wr(task+scene.score,100) end
      if scene.move then
        local code=scene.move*256+(MOVE_INDEX or 1)
        wr(task+0xe8,code)
        wr(task+0xec,code)
      end
      wr(task+32,scene.stage)
      switched=true
    elseif scene.card and rd(task+0xf4)==2 and rd(task+0x100)==0 then
      wr(task+0x100,scene.card)
      switched=true
    end
  end
  if active and not queued and (TAPS or (scene and #scene>1)) then
    local route = TAPS or scene
    L.press("-", DELAY or 190)
    for i=2,#route do
      L.press(route[i],6)
      L.press("-",72)
    end
    queued = true
  end
  if mode==11 and active then
    if rd(task+36)==4 then wr(task+40,event) end
    local vm, script = rd(0x02149604), rd(task+44)
    active = rd(task)==0x0211b5ac and rd(task+40)==event and rd(task+36)==5
      and script~=0 and rd(vm)==script and rd(script)==0x20414b49 and rd(vm+28)==1
    -- ADV 28..32 rolls a topic into local 13. Only the paired tour pins
    -- its four branch destinations, using this ROM's own relocated labels.
    if active and TALK_TOPIC and not pinned then
      local function word(p) return memory.readbyte(p)+256*memory.readbyte(p+1) end
      local function number(p) return word(p)+65536*word(p+2) end
      assert(number(script+0x122)==0x0224cd26 and number(script+0x126)==0x3000d,
             string.format("topic selector %x %x", number(script+0x122), number(script+0x126)))
      local first = script+0x13a
      local target = number(first+20*TALK_TOPIC+16)
      assert(memory.readbyte(script+target)==35, "topic label")
      for i=0,3 do
        local op = first+20*i
        assert(number(op)==0x04240d26 and word(op+14)==i, "topic branch")
        for j=0,3 do memory.writebyte(op+16+j,math.floor(target/256^j)%256) end
      end
      pinned=true
      L.log("TALK_TOPIC " .. TALK_TOPIC)
    end
  end
  if scene and (scene.stage or scene.card) then active = active and switched end
  if SCENE=="battle" then
    active = rd(main+4)==29 and rd(main+32)==task and rd(task+32)==4
  end
  if scene and scene.score then active = active and rd(task+32)==18 end
  if scene and scene.move then
    local child=rd(task+0x3c)
    active = active and rd(task+32)==7 and child~=0 and rd(child)==0x0211c584
      and rd(child+0x274)==scene.move*256+(MOVE_INDEX or 1)
  end
  if SCENE_FLAG then
    local ok = active and memory.readbyte(SCENE_FLAG+shift)==SCENE_VAL
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. SCENE .. " frame " .. n)
      last = ok
    end
  end
  if n%100==0 then
    local obj=rd(main+32)
    L.log(string.format("%d mode %x task %x addr %x states %x %x %x %x vm %x", n,rd(main+4),rd(obj),obj,rd(obj+32),rd(obj+36),rd(obj+40),rd(obj+44),rd(0x02149604)))
  end
end)
