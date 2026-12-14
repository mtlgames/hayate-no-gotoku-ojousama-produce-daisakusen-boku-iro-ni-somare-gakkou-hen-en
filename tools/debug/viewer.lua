-- Inject only into the freshly loaded script, before its first text command.
local rd = memory.readdword
local file = assert(io.open(VIEW, "rb"))
local payload = file:read("*a")
file:close()
local index, installed, ready = 1, false, nil
local starts, ends = {}, {}
L.on_frame(function(n)
  local vm = rd(0x02149604)
  local shift = rd(0x02009d20)-0x0214f420
  if vm==0 or rd(vm+28)~=1 or rd(0x0224d554+shift)~=5 then return end
  local base = rd(vm)
  if not installed then
    local p = base
    while p<base+1024 and not (memory.readbyte(p)==38 and memory.readbyte(p+1)==60
        and memory.readbyte(p+2)==36 and memory.readbyte(p+3)==1) do p=p+1 end
    assert(p<base+1024 and p+#payload<base+rd(base+0x50), "viewer script layout")
    for j=1,#payload do memory.writebyte(p+j-1, payload:byte(j)) end
    for i=1,#IDS do
      starts[i]=p+6
      p=p+8+memory.readbyte(p+5)
      ends[i]=p
    end
    installed=true
  end
  local thread = rd(vm+0x1e6c)
  local pc = rd(thread+0x30)
  if pc~=ends[index] or rd(vm+0x1fa0)~=0 then ready=nil; return end
  ready=ready or n
  if n-ready<12 then return end
  L.shot(string.format("f%06d.png",n))
  L.log(string.format("TEXT %08X f%d",starts[index],n))
  L.log("VIEW " .. IDS[index] .. " frame " .. n)
  if index==#IDS then L.stop(); return end
  index,ready=index+1,nil
  L.press("t128,96",6)
end)
