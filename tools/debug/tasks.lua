-- Trace HuneX task transitions. Optional HOOKS={0x...} logs register arguments.
local rd = memory.readdword
local function reg(i) return memory.getregister("arm9.r" .. i) end
local function dump(a, n)
  local s = ""
  for i = 0, n-1 do s = s .. string.format(" %x", rd(a+4*i)) end
  return s
end
local function trace(pc)
  local previous
  L.on_exec(pc, function()
    local obj = reg(0)
    local state = rd(obj+32)
    if state ~= previous then
      L.log(string.format("%d task %x @%x:%x lr=%x%s", L.frame, pc, obj, state, reg(14), dump(obj, WORDS or 12)))
      previous = state
    end
  end)
end
local function hook(pc)
  local count = 0
  L.on_exec(pc, function()
    if count >= (LIMIT or 12) or L.frame < (FROM or 0) then return end
    count = count+1
    local s = string.format("%d at %x", L.frame, pc)
    for i=0,14 do s = s .. string.format(" %x", reg(i)) end
    if DUMP then s = s .. " |" .. dump(reg(DUMP), WORDS or 12) end
    L.log(s)
  end)
end
L.on_frame(function(n)
  if WATCH and n % (STEP or 30)==0 and n >= (FROM or 350) then
    for _,a in ipairs(WATCH) do L.log(string.format("%d watch %x%s",n,a,dump(a,WORDS or 12))) end
  end
  if n == 2 then
    if not QUIET then
      for a=0x020fd394,0x0212bd30,4 do
        if rd(a)==0x0202dd40 then trace(rd(a-4)) end
      end
    end
    for _,pc in ipairs(HOOKS or {0x02093ed8,0x02093f54}) do hook(pc) end
  end
end)
