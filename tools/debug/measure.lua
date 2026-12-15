-- Local, volatile width probes for windows that need a populated list or a
-- prompt. No save input or file writes. Use after warp.lua.
local rd, wr = memory.readdword, memory.writedword
local function reg(i) return memory.getregister("arm9.r"..i) end
local function write(p,s)
  for i=1,#s do memory.writebyte(p+i-1,s:byte(i)) end
end
if TEST=="category" then
  -- Same message window as a password unlock. Substitute the category for
  -- the invalid-password string without needing to generate a password.
  L.on_exec(0x02023428,function() wr(0x0207da8c,rd(0x02100c98)) end)
elseif TEST=="versus_data" then
  -- Immediately after looking up a local versus slot, r4 holds the
  -- signature calculated by the game. Populate its RAM copy only.
  L.on_exec(0x020e0008,function()
    local p=reg(0)
    assert(p~=0 and reg(4)~=0,"missing versus slot")
    wr(p,reg(4))
    memory.writeword(p+0xe,0)
    for i=0,3 do memory.writeword(p+0xb6+2*i,99) end
    L.log(string.format("VERSUS %x slot %d",p,reg(5)))
  end)
elseif TEST=="date" then
  L.on_exec(0x02080b58,function()
    local p=reg(0)
    memory.writeword(p+8,STRESS_MONTH or 1)
    memory.writeword(p+10,STRESS_DAY or 0)
    write(p+16,(STRESS_NAME or "[ABC] Catherine").."\0")
    for i=0,3 do memory.writeword(p+74+2*i,STRESS_NUM or 12) end
  end)
elseif TEST=="values" or TEST=="rivals" then
  L.on_exec(0x020d30a0,function()
    if TEST=="values" then
      write(reg(1),"@1@n%a@n%d  &0\0")
    else
      write(reg(1),"@1  %1@n@2  %2@n%a\0")
    end
  end)
elseif TEST=="choice" or TEST=="narrator" then
  local file=assert(io.open(PROBE,"rb"))
  local code=file:read("*a")
  file:close()
  local done=false
  L.on_frame(function()
    if done then return end
    local vm=rd(0x02149604)
    local shift=rd(0x02009d20)-0x0214f420
    if vm==0 or rd(vm+28)~=1 or rd(0x0224d554+shift)~=5 then return end
    local p=rd(vm)
    if p==0 or rd(p)~=0x20414b49 then return end
    assert(memory.readword(p+0x12a)==0x3e26)
    write(p+0x12a,code)
    done=true
  end)
end
