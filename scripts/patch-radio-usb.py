# Applies the Kestrel USB (RTL8852CU / RTL8832CU) transport to winawdl's RTL
# radio daemon before it is built. Runs AFTER patch-radio-rtl.py.
# Usage: python patch-radio-usb.py <winawdl folder>
#
# - winawdl_radio.cpp opens only the PCIe register proxy today. This adds
#   --usb vid:pid: libusb (WinUSB on Windows) -> claim_interface_reset_reopen
#   -> WiFiDriver::CreateRadio, the same IRadio the PCIe path serves. The
#   pipe protocol, block-ack session and rate ladder are transport-agnostic;
#   only the PCIe doorbell batching (tx_kick / set_tx_kick_deferred) has no
#   USB counterpart and is skipped when card is null.
# - KestrelUsbIds.h gains the TP-Link 2357:0150 (RTL8832CU). Evidence: the
#   TP-Link Windows driver oem43.inf maps USB\VID_2357&PID_0150 to
#   %RTL8832cu.DeviceDesc% under the RTL8852cu.ndi install section, i.e. the
#   C8852C die the Kestrel HAL already drives (0bda:c832 is the same silicon).
# - radio/CMakeLists.txt adds examples/common to winawdl_radio's include path
#   for DeviceSession.h, the canonical libusb teardown-order holder.
#
# Idempotent; exits with an error when the source no longer matches.
import pathlib
import sys

NL = chr(10)
root = pathlib.Path(sys.argv[1])
radio = root / 'radio' / 'winawdl_radio.cpp'
text = radio.read_text(encoding='utf-8')
MARKER = 'nekodrop (USB)'

INC_OLD = '#include "PcieTransport.h"' + NL
INC_NEW = NL.join([
    '#include "PcieTransport.h"',
    '#include <libusb.h>',
    '#include "DeviceSession.h"',
    '#include "UsbOpen.h"',
    '#include "kestrel/KestrelUsbIds.h"',
    '',
])

USAGE_OLD = '                 "[--no-quick-submit]\\n",' + NL
USAGE_NEW = '                 "[--no-quick-submit] [--usb vid:pid]\\n",' + NL

SIG_OLD = ('bool serve_client(PipeServer &pipe, IRadio &radio, '
           'devourer::PcieTransport &bus,' + NL)
SIG_NEW = ('bool serve_client(PipeServer &pipe, IRadio &radio, '
           'devourer::PcieTransport *bus,' + NL)

KICK_OLD = '    tellings += bus.tx_kick();' + NL
KICK_NEW = ('    if (bus) tellings += bus->tx_kick(); '
            '/* nekodrop (USB): no doorbell on USB */' + NL)

OPT_OLD = '  bool quick_submit = true;' + NL + '};' + NL
OPT_NEW = ('  bool quick_submit = true;' + NL +
           '  std::string usb_id; /* nekodrop (USB): vid:pid, empty = PCIe */' +
           NL + '};' + NL)

PARSE_OLD = NL.join([
    '    else if (argument == "--data-rate" && i + 1 < argc)',
    '      options.data_rate = argv[++i];',
    '',
])
PARSE_NEW = NL.join([
    '    else if (argument == "--data-rate" && i + 1 < argc)',
    '      options.data_rate = argv[++i];',
    '    else if (argument == "--usb" && i + 1 < argc)',
    '      options.usb_id = argv[++i];',
    '',
])

MAIN_OLD = NL.join([
    '  devourer::PcieTransport::Config bus;',
    '  bus.tx_quick_submit = options->quick_submit;',
    '  auto transport = devourer::PcieTransport::Open("win", logger, bus);',
    '  if (!transport) return 1;',
    '  /* The driver owns it from here on; this is for the calls no radio has. */',
    '  const std::shared_ptr<devourer::PcieTransport> card = transport;',
    '  WiFiDriver driver(logger);',
    '  devourer::DeviceConfig config;',
    '  config.tx.retry_limit = options->retries;',
    '  auto radio = driver.CreateRadioPcie(std::move(transport), config);',
    '  if (!radio) return 1;',
    '',
])
MAIN_NEW = NL.join([
    '  WiFiDriver driver(logger);',
    '  devourer::DeviceConfig config;',
    '  config.tx.retry_limit = options->retries;',
    '  /* nekodrop (USB): --usb vid:pid drives a Kestrel USB adapter through',
    '   * libusb (WinUSB on Windows); without it the PCIe register-proxy path',
    '   * below is the original. card stays null on USB: the doorbell batching',
    '   * it serves has no USB counterpart. DeviceSession owns the teardown',
    '   * order (radio -> release -> close -> exit) on every return path. */',
    '  std::shared_ptr<devourer::PcieTransport> card;',
    '  devourer::DeviceSession usb_session{logger};',
    '  std::unique_ptr<IRadio> radio_owner;',
    '  if (!options->usb_id.empty()) {',
    '    uint16_t vid = 0, pid = 0;',
    '    if (std::sscanf(options->usb_id.c_str(), "%hx:%hx", &vid, &pid) != 2 ||',
    '        !kestrel::variant_for_usb_id(vid, pid)) {',
    '      logger->error("radio: --usb {} is not a Kestrel USB vid:pid",',
    '                    options->usb_id);',
    '      return 2;',
    '    }',
    '    libusb_context *ctx = nullptr;',
    '    if (libusb_init(&ctx) < 0) {',
    '      logger->error("radio: libusb_init failed");',
    '      return 1;',
    '    }',
    '    usb_session.adopt_context(ctx);',
    '    libusb_device_handle *handle =',
    '        libusb_open_device_with_vid_pid(ctx, vid, pid);',
    '    if (!handle) {',
    '      logger->error("radio: USB {:04x}:{:04x} not found; is WinUSB bound?",',
    '                    vid, pid);',
    '      return 1;',
    '    }',
    '    std::shared_ptr<devourer::UsbDeviceLock> lock;',
    '    if (devourer::claim_interface_reset_reopen(ctx, handle, logger, true,',
    '                                               lock) != 0) {',
    '      usb_session.adopt_handle(handle);',
    '      return 1;',
    '    }',
    '    usb_session.adopt_handle(handle);',
    '    usb_session.adopt_lock(lock);',
    '    radio_owner = driver.CreateRadio(handle, ctx, lock, config);',
    '  } else {',
    '    devourer::PcieTransport::Config bus;',
    '    bus.tx_quick_submit = options->quick_submit;',
    '    auto transport = devourer::PcieTransport::Open("win", logger, bus);',
    '    if (!transport) return 1;',
    '    /* The driver owns it from here on; this is for the calls no radio has. */',
    '    card = transport;',
    '    radio_owner = driver.CreateRadioPcie(std::move(transport), config);',
    '  }',
    '  if (!radio_owner) return 1;',
    '  usb_session.adopt_device(std::move(radio_owner));',
    '  IRadio *radio = usb_session.device();',
    '',
])

LOOP_OLD = NL.join([
    '    card->set_tx_kick_deferred(options->quick_submit);',
    '    served = serve_client(pipe, *radio, *card, session, capture.get(), channel,',
    '                          logger);',
    '    card->set_tx_kick_deferred(false);',
    '',
])
LOOP_NEW = NL.join([
    '    if (card) card->set_tx_kick_deferred(options->quick_submit);',
    '    served = serve_client(pipe, *radio, card.get(), session, capture.get(),',
    '                          channel, logger);',
    '    if (card) card->set_tx_kick_deferred(false);',
    '',
])

if MARKER in text:
    print('winawdl_radio.cpp: USB transport already patched')
else:
    for what, old in (('the include block', INC_OLD), ('the usage line', USAGE_OLD),
                      ('the serve_client signature', SIG_OLD), ('the doorbell lambda', KICK_OLD),
                      ('the options struct', OPT_OLD), ('the option parser', PARSE_OLD),
                      ('the transport open', MAIN_OLD), ('the client loop', LOOP_OLD)):
        if text.count(old) != 1:
            sys.exit(f'winawdl_radio.cpp: {what} moved; update patch-radio-usb.py')
    text = (text.replace(INC_OLD, INC_NEW).replace(USAGE_OLD, USAGE_NEW)
                .replace(SIG_OLD, SIG_NEW).replace(KICK_OLD, KICK_NEW)
                .replace(OPT_OLD, OPT_NEW).replace(PARSE_OLD, PARSE_NEW)
                .replace(MAIN_OLD, MAIN_NEW).replace(LOOP_OLD, LOOP_NEW))
    radio.write_text(text, encoding='utf-8')
    print('winawdl_radio.cpp: --usb vid:pid drives a Kestrel USB adapter')

# pipe_server.h defines NOMINMAX/WIN32_LEAN_AND_MEAN unconditionally before
# including windows.h. The USB headers pull windows.h in earlier (and the
# target now defines NOMINMAX on the command line), so guard these to avoid
# C4005 macro redefinition under /WX.
ps = root / 'radio' / 'pipe_server.h'
ptext = ps.read_text(encoding='utf-8')
PS_OLD = ('#define WIN32_LEAN_AND_MEAN' + NL + '#define NOMINMAX' + NL)
PS_NEW = NL.join([
    '#ifndef WIN32_LEAN_AND_MEAN',
    '#define WIN32_LEAN_AND_MEAN',
    '#endif',
    '#ifndef NOMINMAX',
    '#define NOMINMAX',
    '#endif',
    '',
])
if '#ifndef NOMINMAX' in ptext:
    print('pipe_server.h: NOMINMAX already guarded')
else:
    if ptext.count(PS_OLD) != 1:
        sys.exit('pipe_server.h: the windows.h setup moved; update patch-radio-usb.py')
    ps.write_text(ptext.replace(PS_OLD, PS_NEW), encoding='utf-8')
    print('pipe_server.h: guarded NOMINMAX/WIN32_LEAN_AND_MEAN')

# The TP-Link RTL8832CU id, from its Windows driver INF (see header comment).
ids = root / 'upstream' / 'devourer' / 'src' / 'kestrel' / 'KestrelUsbIds.h'
itext = ids.read_text(encoding='utf-8')
ID_OLD = ('    {0x35bc, 0x0102, ChipVariant::C8852C}, '
          '/* TP-Link Archer TXE70UH(EU) V1 */' + NL + '};' + NL)
ID_NEW = ('    {0x35bc, 0x0102, ChipVariant::C8852C}, '
          '/* TP-Link Archer TXE70UH(EU) V1 */' + NL +
          '    {0x2357, 0x0150, ChipVariant::C8852C}, '
          '/* TP-Link RTL8832CU (oem43.inf: RTL8832cu -> RTL8852cu.ndi) */' + NL +
          '};' + NL)
if '0x2357, 0x0150' in itext:
    print('KestrelUsbIds.h: TP-Link 2357:0150 already listed')
else:
    if itext.count(ID_OLD) != 1:
        sys.exit('KestrelUsbIds.h: the C8852C id table moved; update patch-radio-usb.py')
    ids.write_text(itext.replace(ID_OLD, ID_NEW), encoding='utf-8')
    print('KestrelUsbIds.h: TP-Link 2357:0150 (RTL8832CU) added')

# SetStationIdentity (the AWDL address-CAM / ACK identity) is gated to PCIe in
# the fork, but HalKestrel::set_station_identity is bus-neutral (H2C addr-cam
# over CH12 + register writes), so allow it on USB too. Without it the card
# never ACKs the iPhone's unicast frames.
dev = root / 'upstream' / 'devourer' / 'src' / 'kestrel' / 'RtlKestrelDevice.cpp'
dtext = dev.read_text(encoding='utf-8')
DEV_OLD = NL.join([
    '  if (!_tx_up || _device.is_usb()) {',
    '    _logger->error("Kestrel: SetStationIdentity needs a PCIe RTL8852BE/CE "',
    '                   "after InitWrite");',
    '    return false;',
    '  }',
    '',
])
DEV_NEW = NL.join([
    '  if (!_tx_up) { /* nekodrop (USB): HAL identity is bus-neutral */',
    '    _logger->error("Kestrel: SetStationIdentity needs InitWrite first");',
    '    return false;',
    '  }',
    '',
])
if 'nekodrop (USB): HAL identity is bus-neutral' in dtext:
    print('RtlKestrelDevice.cpp: USB station identity already enabled')
else:
    if dtext.count(DEV_OLD) != 1:
        sys.exit('RtlKestrelDevice.cpp: SetStationIdentity gate moved; update patch-radio-usb.py')
    dev.write_text(dtext.replace(DEV_OLD, DEV_NEW), encoding='utf-8')
    print('RtlKestrelDevice.cpp: USB station identity enabled')

# DeviceSession.h lives in examples/common, off the radio's include path.
cmake = root / 'radio' / 'CMakeLists.txt'
ctext = cmake.read_text(encoding='utf-8')
CMAKE_OLD = 'winawdl_radio_program(winawdl_radio winawdl_radio.cpp radio_link.h)' + NL
INC_LINE = ('target_include_directories(winawdl_radio PRIVATE '
            '"${WINAWDL_ROOT}/upstream/devourer/examples/common")' + NL)
CMAKE_NEW = (CMAKE_OLD +
             INC_LINE +
             '# libusb/WinUSB headers pull in windows.h; its min/max macros break' + NL +
             '# std::min/std::max in the radio headers.' + NL +
             'target_compile_definitions(winawdl_radio PRIVATE NOMINMAX)' + NL)
if 'examples/common' in ctext and 'NOMINMAX' in ctext:
    print('radio/CMakeLists.txt: DeviceSession include path and NOMINMAX already set')
else:
    # Normalize a previous include-only patch so re-runs converge.
    ctext = ctext.replace(INC_LINE, '')
    if ctext.count(CMAKE_OLD) != 1:
        sys.exit('radio/CMakeLists.txt: winawdl_radio target moved; update patch-radio-usb.py')
    cmake.write_text(ctext.replace(CMAKE_OLD, CMAKE_NEW), encoding='utf-8')
    print('radio/CMakeLists.txt: DeviceSession.h include path and NOMINMAX added')
