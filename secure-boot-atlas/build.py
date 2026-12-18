"""Generate two static, self-contained editions of the Secure Boot Atlas."""
from pathlib import Path
from html import escape as esc
from hashlib import sha256
ROOT = Path(__file__).resolve().parent
refs = {
'capsule':('Microsoft · Firmware update signing','https://learn.microsoft.com/en-us/windows-hardware/drivers/bringup/certifying-and-signing-the-update-package'),
'193':('NIST SP 800-193 · Platform Firmware Resiliency','https://csrc.nist.gov/pubs/sp/800/193/final'),
'intel':('Intel · Boot Guard & key manifests','https://www.intel.com/content/www/us/en/developer/articles/technical/software-security-guidance/resources/key-usage-in-integrated-firmware-images.html'),
'arm':('Trusted Firmware-A · Trusted Board Boot','https://trustedfirmware-a.readthedocs.io/en/lts-v2.14.11/design/trusted-board-boot.html'),
'pi':('UEFI PI 1.9 · Boot Manager','https://uefi.org/specs/PI/1.9/V2_Boot_Manager.html'),
'boot':('UEFI 2.11 §3 · Boot Manager','https://uefi.org/specs/UEFI/2.11/03_Boot_Manager.html'),
'efi':('UEFI 2.11 §32 · Secure Boot & Driver Signing','https://uefi.org/specs/UEFI/2.11/32_Secure_Boot_and_Driver_Signing.html'),
'var':('UEFI 2.11 §8 · Runtime Services','https://uefi.org/specs/UEFI/2.11/08_Services_Runtime_Services.html'),
'win':('Microsoft · Secure the Windows boot process','https://learn.microsoft.com/en-us/windows/security/operating-system-security/system-security/secure-the-windows-10-boot-process'),
'linux':('Ubuntu · UEFI Secure Boot','https://documentation.ubuntu.com/security/security-features/platform-protections/secure-boot/'),
'sbat':('shim · SBAT','https://github.com/rhboot/shim/blob/main/SBAT.md'),
'uki':('UAPI · Unified Kernel Images','https://uapi-group.org/specifications/specs/unified_kernel_image/'),
'mod':('Linux · Module signing','https://docs.kernel.org/admin-guide/module-signing.html'),
'verity':('Linux · dm-verity','https://docs.kernel.org/admin-guide/device-mapper/verity.html'),
'keys':('Microsoft · Key creation & management','https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/windows-secure-boot-key-creation-and-management-guidance?view=windows-10'),
'move':('Microsoft · Secure Boot certificate updates','https://learn.microsoft.com/en-us/troubleshoot/windows-client/windows-security/update-secure-boot-certificates'),
'media':('Microsoft · Bootable media updates','https://support.microsoft.com/en-us/servicing/os/windows/2025/02/updating-windows-bootable-media-to-use-the-pca2023-signed-boot-manager'),
'revoke':('Microsoft · CVE-2023-24932 deployment','https://support.microsoft.com/en-us/servicing/os/windows/2025/02/enterprise-deployment-guidance-for-cve-2023-24932'),
'ps':('PowerShell · SecureBoot','https://learn.microsoft.com/en-us/powershell/module/secureboot/?view=windowsserver2025-ps'),
'mok':('mokutil · Manual','https://github.com/lcp/mokutil/blob/master/man/mokutil.1')}
def asset(name):
    return name+'?v='+sha256((ROOT/name).read_bytes()).hexdigest()[:12]

def render(zh):
    def t(en,cn):return cn if zh else en
    def p(*lines):return ''.join('<p>'+esc(line)+'</p>' for line in lines)
    def h(s):return '<h3>'+esc(s)+'</h3>'
    def note(a,b):return f'<aside><b>{esc(a)}</b>{p(b)}</aside>'
    def flow(title,*steps):
        return '<figure><figcaption>'+esc(title)+'</figcaption><ol class="flow">'+''.join(f'<li><b>{esc(a)}</b><span>{esc(b)}</span></li>' for a,b in steps)+'</ol></figure>'
    def table(cols,*rows):
        return '<div class="gridtable"><table><thead><tr>'+''.join(f'<th scope="col">{esc(x)}</th>' for x in cols)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<th scope="row">{esc(v)}</th>' if not i else f'<td data-col="{esc(cols[i])}">{esc(v)}</td>' for i,v in enumerate(row))+'</tr>' for row in rows)+'</tbody></table></div>'
    chapters=[]
    def chapter(key,short,long,body,links):
        n=f'{len(chapters)+1:02}'
        sources=''.join(f'<a href="{esc(refs[k][1])}" target="_blank" rel="noopener noreferrer">{esc(refs[k][0])} ↗</a>' for k in links.split())
        chapters.append((key,short,n,f'<section id="{key}"><div class="kicker">{n} / {short}</div><h2>{long}</h2>{body}<div class="refs">{sources}</div></section>'))

    b=p(t('A signature only tells you that a particular key approved particular bytes. Why believe that key? Start with something an ordinary firmware rewrite cannot replace: immutable verification code and a protected trust anchor, such as a public-key digest in one-time programmable storage. The private signing key stays with the signer.',
          '签名只能说明某把密钥认可过一组特定字节。凭什么信这把密钥？先找到普通固件更新替换不了的东西：不可变的验证代码，以及受保护的信任锚，例如一次性可编程存储中的公钥摘要。签名私钥留在签发方。'))
    b+=flow(t('One handoff, repeated at each boundary','一次交接：后续每层都要重新回答这四个问题'),
        (t('Identify','认钥'),t('Does this public key match the protected anchor?','公钥的摘要与受保护的锚一致吗？')),
        (t('Authenticate','验签'),t('Who signed the manifest and its version?','清单及其版本由谁签发？')),
        (t('Bind','比对'),t('Do the covered bytes match the signed digest?','受保护区域的实际摘要与清单一致吗？')),
        (t('Authorize','放行'),t('Is the version allowed? Execute only checked code.','版本允许吗？交给已验证的代码执行。')))
    b+=h(t('Example: a signed firmware manifest','例子：一张签过名的固件清单'))
    b+='<pre><code>'+esc('anchor = SHA256(public_key)\nmanifest = { target: "board-A", offset: 0x4000,\n             length: 0x8000, digest: H(image), svn: 12 }\nsignature = Sign(release_key, encode(manifest))')+'</code></pre>'
    b+=p(t('In this teaching design a protected minimum security version (SVN) is 11. Version 12 may pass. A legitimately signed version 9 still fails. Replacing both the firmware and its public key fails the anchor check. Replacing bytes outside the measured range is a different problem: the verifier must cover every security-critical input, validate lengths and bind the target board.',
          '假设该设计用受保护的计数器保存最低安全版本号（SVN）11。版本 12 有机会通过，签名完全正确的版本 9 也会被拒绝。把固件和公钥一起换掉，过不了锚点检查。若改的是覆盖区外的内容，情况就不同了：检查范围必须包含关键输入，还要检查长度并绑定目标板型。'),
          t('The verifier must protect the checked copy until execution. A writable buffer or DMA that changes it after verification breaks the handoff. Lock flash regions and policy storage, contain DMA and authenticate the recovery path. The exact controls are platform-specific.',
          '从校验到执行之间也要保护那份代码。如果可写缓冲区或 DMA 能在校验后改写它，交接就失效了。平台还需保护闪存区域和策略存储，限制 DMA，并验证恢复路径。具体控制取决于硬件。'))
    b+=table([t('Mechanism','机制'),t('Question','回答的问题'),t('What is missing?','不能单独证明什么？')],
        (t('Verified boot','验证启动'),t('May this image execute now?','这个镜像现在允许执行吗？'),t('A trusted but vulnerable version can pass without a freshness rule.','若无防回滚规则，受信但有漏洞的版本也可能通过。')),
        (t('Measured boot','度量启动'),t('What was recorded? A typical TPM extends PCR ← H(PCR ‖ digest).','记录了什么？典型 TPM 操作是 PCR ← H(PCR ‖ 摘要)。'),t('A measurement by itself does not block execution.','度量本身不拦截执行。')),
        (t('Attestation','证明'),t('Do signed measurements and the event log match a verifier’s policy?','签名度量和事件日志是否符合验证方策略？'),t('A fresh quote needs a trusted key, nonce and policy interpretation.','新鲜的 Quote 也要验证密钥、随机挑战和参考策略。')))
    b+=f'<a class="related" href="/trusted-boot-attestation-atlas/{t("index.html","index.zh.html")}">{t("Continue with TPMs and remote attestation","延伸阅读：TPM 与远程证明")} ↗</a>'
    chapter('chain',t('Trust chain','信任链'),t('Who checks the first instruction?','第一条指令由谁验证？'),b,'193 efi')

    b=p(t('A silicon root and a UEFI Platform Key solve different problems. The first establishes confidence in the firmware that interprets boot policy. The second governs changes to that policy. A UEFI setting cannot retroactively authenticate firmware that has already executed.',
        '芯片信任根和 UEFI 平台密钥解决的是两个问题。前者让我们有依据相信解释策略的固件；后者控制谁能改策略。UEFI 的开关不能回头验证已经执行过的固件。'))
    b+=h('Intel Boot Guard · '+t('an x86 verified-boot example','x86 验证启动示例'))
    b+=flow(t('Two authorities meet before the first BIOS block','首段 BIOS 执行前，两条授权关系汇合'),
        ('CPU → ACM',t('Hardware authenticates Intel’s startup module.','硬件认证 Intel 签发的启动认证代码模块。')),
        ('OEM → KM',t('Provisioned OEM key digest anchors the Key Manifest.','预置的 OEM 密钥摘要锚定密钥清单。')),
        ('KM → BPM',t('An authorized key authenticates the Boot Policy Manifest.','获授权密钥验证启动策略清单。')),
        ('BPM → IBB',t('The ACM checks the initial boot block regions.','ACM 核对初始启动块的受保护区段。')))
    b+=p(t('The IBB must carry trust into the rest of the BIOS. Check exactly which regions are covered and what policy is provisioned on this SKU. A measured-only policy records evidence but does not provide verified-boot enforcement. A failure may halt, reset or select a recovery path depending on platform policy.',
        'IBB 要把验证责任延续到后续 BIOS。审查时要对照具体机型的实际覆盖区和已写入策略。只度量不等于强制验证；失败后是停机、复位还是转入恢复路径由平台策略决定。'))
    b+=h('Arm Trusted Firmware-A · '+t('a different handoff','另一条交接路径'))
    b+=flow(t('Example TF-A Trusted Board Boot configuration','TF-A Trusted Board Boot 典型配置'),
        ('BL1 / ROTPK',t('ROM code anchors the root public key or its digest.','只读代码以根公钥或其摘要为锚。')),
        ('BL2',t('BL1 verifies the trusted boot firmware certificate and BL2 digest.','BL1 验证启动固件证书及 BL2 摘要。')),
        ('BL3x',t('BL2 verifies key and content certificates for later images.','BL2 验证后续各镜像的密钥和内容证书。')),
        ('BL33',t('Non-secure firmware may be UEFI or U-Boot.','普通世界载荷可以是 UEFI 或 U-Boot。')))
    b+=p(t('BL31 supplies EL3 runtime firmware; optional BL32 supplies secure payload functionality. BL33 is the normal-world payload. The certificate graph is not a claim that BL31 signs BL32 or that every board uses these stages. Some platforms use a separate ROM loader or different secure processors.',
        'BL31 提供 EL3 运行时固件，BL32 是可选的安全载荷，BL33 是普通世界载荷。证书授权图不代表 BL31 给 BL32 签名，也不是每块板都用这些阶段。部分平台另有 ROM 加载器或独立安全处理器。'))
    b+=note(t('Provisioning comes first','量产阶段先建立信任'),t('Before locking irreversible settings, validate the board identity, key digest, failure policy, recovery image and test vectors on a pilot unit. Record the public fingerprints and ownership. Protect, detect and recover are separate requirements.',
        '锁定不可逆配置前，先在样机核对板型、密钥摘要、失败策略、恢复镜像和测试向量，登记公开指纹及归属。保护、检测和恢复是三项不同要求。'))
    b+=h(t('Who checks a BIOS update?','BIOS 更新由谁验证？'))
    b+=p(t('Consider an OEM update delivered by Windows. Windows checks the driver package catalog. Firmware then checks the payload under its firmware update policy. A UEFI capsule is a delivery container, not a grant of authority. The firmware update key need not be the PK or a db signer. After reset, the normal hardware boot policy must still accept the written image.',
        '以 Windows 分发的 OEM 固件更新为例：Windows 先检查驱动包目录签名，平台固件再按固件更新策略验证载荷。UEFI Capsule 是投递容器，不是授权凭据。固件更新密钥不必是 PK，也不一定在 db 中。复位后，写入的镜像还要重新通过硬件启动策略。'))
    b+=flow(t('An A/B design for power-loss recovery','断电恢复设计示例：A/B 双槽'),
        (t('A active','从 A 运行'),t('Verify the signed update and board identity.','核验更新签名和板型。')),
        (t('Stage B','写入 B'),t('Write the inactive slot; read it back and verify.','写入非活动槽，回读校验。')),
        (t('Trial boot','试启 B'),t('Recheck B at boot and require a health signal.','启动时重新验证 B，等待健康确认。')),
        (t('Commit','确认切换'),t('Advance the version floor only with an eligible recovery path.','确认有合规救援路径后再抬高版本下限。')))
    b+=p(t('If power fails while writing B, A can still be used only if it remains valid under the enforced minimum version. Slot metadata itself needs protection. This design is an example, not a property of every capsule implementation.',
        '若写 B 途中断电，只有仍满足当前最低版本要求的 A 才能作为退路。槽位选择元数据也需要保护。双槽是设计示例，不是所有 Capsule 实现都具备的能力。'))
    chapter('silicon',t('Silicon & firmware','芯片与固件'),t('From reset to trusted firmware','从芯片复位到受信固件'),b,'intel arm 193 capsule')

    b=flow(t('A common PI firmware path, not a compulsory implementation','常见 PI 固件路径，并非 UEFI 强制的唯一实现'),
        ('SEC',t('Reset entry, temporary execution environment.','复位入口与临时执行环境。')),
        ('PEI',t('Initialize permanent memory and pass handoff data.','初始化永久内存并传递交接数据。')),
        ('DXE',t('Dispatch firmware drivers, build services and device paths.','调度固件驱动，建立服务和设备路径。')),
        ('BDS',t('Select a boot option and try the EFI application.','选择启动项，尝试运行 EFI 应用。')))
    b+=p(t('Firmware’s boot manager interprets BootOrder and Boot#### entries; BootNext can request a one-time choice. An entry can resolve to a PE/COFF application on the EFI System Partition (ESP). Selecting a path is not authorizing a binary. The firmware boot manager is not Windows Boot Manager.',
        '固件启动管理器解析 BootOrder 和 Boot####；BootNext 可以指定一次性选择。启动项可能指向 EFI 系统分区（ESP）中的 PE/COFF 应用。选择路径不等于授权二进制文件。这里的固件启动管理器也不是 Windows Boot Manager。'))
    b+=h(t('What happens when an EFI image is loaded?','一个 EFI 镜像被加载时会发生什么？'))
    b+=flow(t('Illustrative policy for an external EFI image under enforcement','强制验证模式下，外部 EFI 镜像的一条典型判定路径'),
        (t('Parse','解析'),t('Check format and calculate the PE/COFF image digest.','检查格式，计算 PE/COFF 镜像摘要。')),
        (t('Deny','查禁'),t('An applicable dbx revocation takes precedence.','适用的 dbx 禁止项优先。')),
        (t('Allow','查允许项'),t('Check an allowed digest or a valid signature chaining to db.','检查受信摘要，或验证能追溯到 db 的有效签名。')),
        (t('Dispatch','调度'),t('Start only when platform policy permits.','满足平台策略才可启动。')))
    b+=p(t('Authenticode hashes defined PE regions, excluding fields such as the checksum and the certificate table itself. A raw whole-file SHA-256 is useful for inventory but need not equal the EFI authorization digest. A valid signature from an unknown signer is not enough. In the hash-authorization case an unsigned image can still be explicitly authorized by its image digest.',
        'Authenticode 对 PE 中规定的区域计算摘要，排除校验和、证书表等字段。整文件 SHA-256 可用于清点，但不一定等于 EFI 授权摘要。陌生签名者签出的有效签名不够；若策略明确允许某个镜像摘要，即使镜像未签名，也可能被授权。'),
        t('An unauthorized image is not started by this policy. The manager may try another entry. Firmware-contained drivers, external Option ROMs and removable-media paths may have different trust policies. After ExitBootServices the OS assumes responsibility; UEFI does not continuously check kernel modules or applications.',
        '策略拒绝的是这个镜像，启动管理器可能继续尝试其他项。固件卷内驱动、外部设备 Option ROM、可移动介质可能采用不同策略。ExitBootServices 后，OS 接管；UEFI 不会持续检查内核模块或应用。'))
    b+=table([t('Mode','模式'),t('What it means','含义'),t('What to inspect','排查重点')],
        ('Setup',t('No enrolled PK; provisioning state.','尚未注册 PK，处于配置阶段。'),t('Do not treat initial enrollment as ordinary authenticated maintenance.','首次配置不是已启用后的常规认证更新。')),
        ('User',t('PK enrolled; authenticated policy updates apply.','已注册 PK，策略变更要认证。'),t('Also read SecureBoot to confirm enforcement.','还要读取 SecureBoot 确认本次启动是否强制执行。')),
        ('Audit',t('Evaluation and logging rather than enforcement.','评估和记录，不强制拦截。'),t('Useful for testing; not proof of blocking.','适合测试，不是拦截已生效的证据。')),
        ('Deployed',t('A stricter operational state with restricted transitions.','限制模式转换的运行状态。'),t('Check actual platform support and controls.','以平台支持和实际控制项为准。')))
    chapter('uefi','UEFI Secure Boot',t('Selecting a file is not trusting it','选中启动文件，不代表信任它'),b,'pi boot efi var')

    b=p(t('Read the diagram as permission to change a variable, not as a certificate chain inside a boot file. Under normal User Mode maintenance, the current PK authorizes its own replacement or removal and changes to KEK. A registered KEK or the PK can authorize a change to db or dbx.',
        '图中的箭头表示谁有权修改变量，不是启动文件里的证书链。正常 User Mode 维护中，现有 PK 授权自身的替换或移除，以及 KEK 的修改。已登记的 KEK 或 PK 可授权更新 db、dbx。'))
    b+=f"""<figure><figcaption>{t('Policy update rights · User Mode','策略更新权限 · User Mode')}</figcaption>
    <div class="policy"><div><b>PK</b>{t('Platform owner','平台所有者')}</div>
    <span>↓ {t('authorizes changes to','授权修改')}</span>
    <div><b>KEK</b>{t('Policy maintainers','策略维护方')}</div>
    <span>↓ {t('KEK or PK authorizes','KEK 或 PK 授权')}</span>
    <div class="pair"><div><b>db</b>{t('Allowed signers / images','允许的签发者或镜像')}</div>
    <div><b>dbx</b>{t('Forbidden entries','禁止项')}</div></div></div></figure>"""
    b+=table([t('Variable','变量'),t('What is stored','存放什么'),t('Practical consequence','实际影响')],
        ('PK · Platform Key',t('A single public platform key entry, commonly an X.509 certificate.','一个平台公钥条目，常用 X.509 证书承载。'),t('Controls ownership. Not usually the key that signs bootloaders.','决定平台控制权，通常不为引导器签名。')),
        ('KEK · Key Exchange Key',t('Public keys or certificates for authorized updaters.','获准维护数据库的公钥或证书。'),t('Adding a vendor here delegates update authority, not execution permission.','加入厂商是在委托更新权，不是直接授权其程序运行。')),
        ('db',t('Authorized certificates or specific image digests.','受信证书或特定镜像摘要。'),t('A CA can cover many releases. A digest targets one covered image.','CA 可覆盖多个版本；摘要只针对特定镜像内容。')),
        ('dbx',t('Forbidden image hashes, certificates or certificate hash records.','被禁的镜像哈希、证书或证书哈希记录。'),t('An applicable denial wins over an allowance. Check record type and any revocation time.','适用的禁止项优先于允许项；需看条目类型和撤销时间条件。')))
    b+=h(t('One supplier, two signatures','同一个厂商，两种不同的签名'))
    b+=p(t('A supplier ships loader.efi and an update for db. The release service signs the image digest with the private key of a leaf certificate. Firmware validates the image signature and a permitted certificate path to a trusted db entry, subject to dbx. A different service uses an authorized KEK private key to sign the database update. The first signature covers code; the second covers a policy change.',
        '厂商同时交付 loader.efi 和一份 db 更新。发布服务用叶证书对应的私钥对镜像摘要签名。固件验证镜像签名，检查证书路径能否通向 db 中的受信条目，同时检查 dbx。另一套服务使用已获授权的 KEK 私钥签署数据库更新。前一份签名保护代码，后一份签名保护策略变更。'))
    b+=h(t('Inside an authenticated update','把一次认证更新拆开看'))
    b+=p(t('An EFI_SIGNATURE_LIST (often .esl) groups entries of the same type and size. Each includes an owner GUID and data. The GUID is a label, not cryptographic proof. A common time-based .auth update wraps the payload with a timestamp and a PKCS#7 signature. The signed input binds the variable name, namespace GUID, attributes, time and new data.',
        'EFI_SIGNATURE_LIST（常见扩展名 .esl）把类型与尺寸一致的条目放在一起。每项带有所有者 GUID 和数据；GUID 只是标识，不是授权证明。常见的时间认证更新包 .auth 在载荷之前带有时间戳与 PKCS#7 签名，签名绑定变量名、命名空间 GUID、属性、时间与新数据。'),
        t('Firmware checks the signer and freshness rules for the requested operation. A replacement normally needs a later timestamp; append has distinct rules. Replacing db with a one-entry list can silently discard other required signers. A successful update authorizes a policy change, not the execution of every file signed by the updater.',
        '固件检查签发者以及对应操作的防重放规则。替换通常要求更新的时间戳，追加的规则不同。用仅含一项的列表替换整个 db，可能意外删除其他必要签发者。更新包验签成功说明策略变更获准，不说明更新者签的所有程序都能启动。'))
    b+=note(t('First enrollment','首次配置'),t('On a controlled factory platform in Setup Mode, provision and verify the intended databases and KEK before enrolling PK last. Reboot and inspect actual enforcement. This is not a reason to clear keys on a deployed computer.',
        '在受控工厂环境的 Setup Mode 下，先配置并核对目标数据库与 KEK，最后注册 PK。重启后检查实际强制状态。不要为了日常换证清空已部署机器的密钥。'))
    chapter('keys',t('Keys & databases','密钥与数据库'),t('Who can change the rules?','谁有权修改启动规则？'),b,'efi var keys')

    b=h('Windows')+flow(t('Who checks the next component?','谁负责检查下一段代码？'),
        ('UEFI',t('Checks the Windows EFI boot manager.','检查 Windows EFI 启动管理器。')),
        ('bootmgfw.efi',t('Selects a BCD entry and authenticates the OS loader.','根据 BCD 选择启动项并验证 OS 加载器。')),
        ('winload.efi',t('Checks and loads the kernel and early components.','验证并装入内核和早期组件。')),
        ('ntoskrnl.exe',t('Code Integrity and early driver policy take over.','代码完整性检查与启动驱动策略接力。')))
    b+=p(t('Windows Trusted Boot continues where firmware authorization ends. ELAM (Early Launch Anti-Malware) starts before other third-party boot drivers to classify them. BitLocker can use TPM measurements to decide whether to release keys. A recovery prompt can therefore appear after an authorized firmware change; it is not proof that firmware rejected a signature.',
        'Windows 的 Trusted Boot 继续执行固件之后的检查。ELAM（早期启动反恶意软件）先于其他第三方启动驱动运行，对其进行分类。BitLocker 可根据 TPM 度量决定是否释放密钥。因此，合法固件变更后也可能出现恢复提示，这并不意味着固件拒绝了签名。'))
    b+=h('Linux · Ubuntu')+flow(t('A typical distribution path','常见发行版路径'),
        ('UEFI → shim',t('Firmware authorizes the first EFI image.','固件授权第一个 EFI 镜像。')),
        ('shim → GRUB',t('shim applies its embedded trust and local policy.','shim 应用内置证书与本地策略。')),
        ('GRUB → Linux',t('Checks the kernel via the shim verification path.','通过 shim 验证接口检查内核。')),
        ('Linux → .ko',t('Kernel keyrings and policy govern modules.','内核密钥环和策略决定模块能否加载。')))
    b+=p(t('Machine Owner Keys (MOK) are managed through shim, not firmware db. A local module key can support a DKMS driver without granting firmware-wide boot rights. Its allowed use depends on certificate restrictions, shim and distribution policy. SBAT compares signed component generation metadata to revocation policy; it can retire a vulnerable GRUB generation without removing an entire firmware CA.',
        '机器所有者密钥（MOK）由 shim 体系管理，不是固件 db。可让本地 DKMS 驱动使用模块签名密钥，而不授予整个平台的 EFI 启动权限。实际用途受证书限制、shim 与发行版策略约束。SBAT 把签名镜像中的组件代际元数据与撤销策略比较，可淘汰存在漏洞的一代 GRUB，而不必从固件删除整个 CA。'))
    b+=h(t('Where does verification stop?','验证到哪里结束？'))
    b+=table([t('Layout','布局'),t('Covered','保护范围'),t('Check separately','仍需检查')],
        (t('Separate initrd','外置 initrd'),t('A signed kernel protects the kernel image.','内核签名覆盖内核镜像。'),t('External initrd, configuration and command line are not automatically covered.','外置 initrd、配置、命令行并不自动受保护。')),
        ('UKI',t('A signed Unified Kernel Image can bind the EFI stub, .linux, .initrd and .cmdline sections together.','签名统一内核镜像可将 EFI stub、.linux、.initrd 和 .cmdline 一起绑定。'),t('Inspect external add-ons and command-line overrides under the chosen stub policy.','检查具体 stub 如何处理额外文件和外部参数。')),
        ('dm-verity',t('Checks read-only disk blocks against a Merkle tree as they are read.','读取时通过 Merkle 树验证只读磁盘块。'),t('Anchor the root digest, for example in the signed UKI. A replaceable root cannot authenticate the disk.','根摘要应来自可信位置，例如签名 UKI。可任意替换的根无法认证磁盘。')))
    chapter('os',t('Windows & Linux','Windows 与 Linux'),t('After the first EFI image','第一个 EFI 镜像之后'),b,'win linux sbat mod uki verity')

    b=p(t('Separate the platform owner, database maintainer and image signer. Keep private keys out of firmware and build logs. For an enterprise signing service, protect root keys offline, use an HSM with role separation, and record who approved which digest, release, device family and key ID. Test backup custody and recovery before the first incident.',
        '把平台所有者、数据库维护方和镜像签发者分开。私钥不写入固件，也不出现在构建日志中。企业签名服务可将根私钥离线保管，用硬件安全模块（HSM）实施分权审批，记录批准人、摘要、版本、机型和密钥标识。在出事前验证备份托管和恢复流程。'))
    b+=flow(t('Routine migration · preserve a tested path at every step','计划内轮换 · 每一步都要保留验证过的可用路径'),
        (t('Inventory','盘点'),t('Fingerprint active keys, boot files, recovery media and firmware defaults.','记录活动密钥指纹、启动文件、救援介质和出厂默认值。')),
        (t('Add trust','先建立新信任'),t('Stage the new authority alongside the old. Read back the variables.','增补新授权，暂保留旧授权，回读变量。')),
        (t('Migrate','迁移镜像'),t('Update disk, PXE and rescue images. Test cold boot and recovery.','更新磁盘、PXE 和救援镜像，实测冷启动与恢复。')),
        (t('Retire','再停用旧路径'),t('Remove obsolete trust or apply the targeted revocation. Retest.','移除过期授权或实施针对性撤销，再次验证。')))
    b+=h(t('Worked example: Microsoft’s 2011 → 2023 transition','实例：微软 2011 → 2023 证书迁移'))
    b+=table([t('Role','用途'),t('Previous authority','原授权'),t('Replacement','新授权')],
        ('KEK','Microsoft Corporation KEK CA 2011','Microsoft Corporation KEK 2K CA 2023'),
        ('db · Windows','Microsoft Windows Production PCA 2011','Windows UEFI CA 2023'),
        ('db · '+t('Third-party loaders','第三方加载器'),'Microsoft Corporation UEFI CA 2011','Microsoft UEFI CA 2023'),
        ('db · Option ROM','Microsoft Corporation UEFI CA 2011','Microsoft Option ROM UEFI CA 2023'))
    b+=p(t('The split lets a platform trust third-party loaders and expansion-card firmware independently. The table is not an instruction to enroll all four. Check the OEM profile, Windows servicing state, firmware support and whether Linux or add-in cards depend on these signers.',
        '拆分后，可以分别决定是否信任第三方加载器和扩展卡固件。这张表不是要求所有机器装齐四项。应核对 OEM 配置、Windows 更新状态和固件支持，确认 Linux 与扩展卡分别依赖哪些签发者。'),
        t('Expiration is not the same as a dbx denial. Existing systems can continue booting yet miss future signed boot protections. A separate example is CVE-2023-24932: enforcing revocations against older signed boot managers can also invalidate old installation media. Use the applicable vendor deployment plan, not a blanket certificate deletion.',
        '证书到期不等于加入 dbx。现有系统可能照常启动，却无法获得后续签名启动保护。另一个独立例子是 CVE-2023-24932：对旧版已签名启动管理器实施撤销，也可能让旧安装盘失效。应按照适用的厂商方案部署，而不是一律删除旧证书。'))
    b+=note(t('Before an irreversible change','不可逆变更前'),t('Verify access to recovery keys, test representative hardware and keep an independently bootable rescue path. Check what a factory reset would restore. If a key is compromised, contain signing immediately and use a vendor incident plan rather than an extended overlap.',
        '先确认恢复密钥可取用，用代表机型验证独立救援路径，并确认恢复出厂设置会载入什么策略。若已发生密钥泄露，应立即隔离签发能力，按厂商应急方案处理，不能沿用漫长的双信任窗口。'))
    chapter('rotation',t('Certificate lifecycle','证书生命周期'),t('Rotate trust without losing recovery','换证时，别把救援盘锁在门外'),b,'keys move media revoke')

    b=p(t('Imagine a disk and a USB recovery drive, both originally signed by A. B is the new signer. Each image has one valid signature; the only policy inputs are signer entries. Switch one condition at a time. This is a local model, not a firmware tool.',
        '假设内置磁盘和救援 U 盘原来都由 A 签名，新签发者是 B。每个镜像只有一个有效签名，模型仅考虑签发者的允许与禁止项。试着一次改变一个条件。演示只在浏览器内运行，不会读取或修改设备。'))
    controls=[t('Add B to db','将 B 加入 db'),t('Sign disk image with B','磁盘镜像改由 B 签名'),t('Sign USB image with B','救援镜像改由 B 签名'),t('Forbid A in dbx','将 A 加入 dbx')]
    b+='<div class="lab" hidden><fieldset><legend>'+t('Migration controls','换证操作')+'</legend>'+''.join(f'<label><input type="checkbox"> {v}</label>' for v in controls)+'</fieldset>'
    b+=f"""<div class="results" aria-live="polite"><code></code><div><b>{t('Disk','磁盘')}</b><output></output></div><div><b>{t('Rescue USB','救援 U 盘')}</b><output></output></div></div>
    <button type="button">{t('Reset scenario','重置场景')} ↺</button></div>"""
    b+=note(t('Try revoking early','试试提前撤销'),t('Add B, switch only the disk to B, then forbid A. The disk works, but the USB fails even though A is still in db. Switching the USB to B restores both paths in this model. On a real device test both paths before revocation.',
        '加入 B，只把磁盘换成 B 签名，然后禁止 A。此时磁盘能启动，但 U 盘被拒绝，即使 db 里仍有 A。把救援镜像也换成 B，两条路径才都能通过。在真实设备上，应在撤销之前实测两条路径。'))
    chapter('lab',t('Rotation lab','换证实验'),t('Can both images still boot?','两份镜像还能启动吗？'),b,'efi revoke')

    b=p(t('Start with read-only evidence. Record firmware version, boot mode, selected file and exact failure message before changing anything. Run the following with appropriate local administrator privileges. Tool availability depends on the platform.',
        '先只读取证。改动前记录固件版本、启动模式、选中的文件和完整报错。以下命令在有相应管理员权限的本机执行，工具是否可用取决于平台。'))
    b+=h('Windows · PowerShell')+"""<pre><code>Confirm-SecureBootUEFI
'PK','KEK','db','dbx' | ForEach-Object {
    Get-SecureBootUEFI -Name $_ |
        Select-Object Name, Attributes, @{N='Size';E={$_.Bytes.Length}}
}</code></pre>"""
    b+=p(t('True is the firmware Secure Boot state, not an audit of the silicon root. An unsupported platform or insufficient privilege is not False. Size is a byte count only. To identify a CA, parse the EFI signature lists and compare certificate fingerprints to the approved inventory.',
        'True 表示固件报告安全启动已启用，不是对芯片信任根的审计。平台不支持或权限不足不等于 False。Size 只是字节数；确认 CA 时要解析 EFI 签名列表，对照批准清单核验证书指纹。'))
    b+=h('Linux · mokutil / sbsigntool')+"""<pre><code>mokutil --sb-state
mokutil --db
mokutil --dbx
mokutil --list-enrolled
sbverify --list /boot/efi/EFI/ubuntu/shimx64.efi</code></pre>"""
    b+=p(t('The last path is an x86-64 Ubuntu example. Substitute the actual EFI image on the mounted ESP. The first three commands query firmware state and databases; --list-enrolled lists MOK entries. sbverify --list displays embedded signatures, not a verdict on dbx, SBAT or the active firmware policy.',
        '最后一条路径以 x86-64 Ubuntu 为例，请替换为已挂载 ESP 中的实际 EFI 文件。前三条查询固件状态与数据库，--list-enrolled 列出 MOK。sbverify --list 展示嵌入签名，不代表通过了 dbx、SBAT 或当前固件策略。'))
    b+=table([t('Symptom','现象'),t('Start here','优先定位'),t('Evidence to collect','要找的证据')],
        (t('No firmware UI after update','更新后进不了固件界面'),t('Early platform initialization','早期平台初始化'),t('Board diagnostic codes, power, firmware revision and authorized recovery procedure; not necessarily a signature error.','查主板诊断码、供电、固件版本、授权恢复流程；不一定是签名错误。')),
        (t('Only old USB fails','只有旧 U 盘失败'),t('EFI image and revocations','EFI 镜像及撤销项'),t('Actual removable-media loader, signer, digest and revocation state.','核对实际可移动介质加载器、签发者、摘要与撤销状态。')),
        (t('shim starts, GRUB fails','shim 运行后 GRUB 失败'),t('Distribution policy','发行版策略'),t('Match shim and GRUB packages, signer and SBAT generations.','核对 shim 和 GRUB 包版本、签发者及 SBAT 代际。')),
        (t('Linux runs, driver fails','Linux 能启动，驱动失败'),t('Module enforcement','模块策略'),t('Inspect kernel logs, module signature and trusted keyring. Do not assume a missing firmware CA.','检查内核日志、模块签名和内核信任密钥环，不要直接归因于固件缺 CA。')))
    chapter('checks',t('Read-only checks','只读检查'),t('Locate the first failed handoff','找到第一个失败的交接点'),b,'ps mok linux mod')
    nav=''.join(f'<a href="#{key}"><span>{n}</span>{short}</a>' for key,short,n,_ in chapters)
    home='../'+t('index.html','index.zh.html')
    title=t('Secure Boot','安全启动')
    hero=[('01',t('Silicon','芯片'),'ROM / OTP'),('02',t('Firmware','固件'),'BIOS / TF-A'),('03',t('EFI loader','引导器'),'PE / COFF'),('04',t('OS kernel','系统内核'),'OS POLICY')]
    nodes=''.join(f'<li><small>{n}</small><b>{v}</b><span>{d}</span></li>' for n,v,d in hero)
    return f"""<!doctype html>
<html lang="{t('en','zh-CN')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · ShundaZhang</title>
<link rel="icon" href="../favicon.svg">
<link rel="stylesheet" href="{asset('boot.css')}">
<script src="../language.js"></script>
<script defer src="{asset('boot.js')}"></script>
</head>
<body id="top">
<header><div class="wrap"><a href="{home}">← {t('Home','返回主页')}</a>
<div class="lang"><a data-atlas-lang="en" href="index.html" lang="en" aria-current="{t('page','false')}">EN</a><a data-atlas-lang="zh" href="index.zh.html" lang="zh-CN" aria-current="{t('false','page')}">中文</a></div></div></header>
<div class="hero"><div class="wrap">
<div><div class="kicker">19 / PLATFORM SECURITY</div>
<h1>{title}</h1>
<p>{t('From the first instruction to the OS kernel: who verifies the next image, and who can change the keys?', '从芯片复位到操作系统内核，谁在验证下一段代码？谁又有权更换验证它的密钥？')}</p>
<a class="cta" href="#chain">{t('Follow the chain','沿信任链阅读')} ↓</a><a href="#lab">{t('Try key rotation','体验证书轮换')} ↗</a></div>
<div class="circuit"><div class="chip" aria-hidden="true"><svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="3"><path d="M32 6 53 14V30Q53 47 32 58Q11 47 11 30V14Z"/><path d="M21 31l8 8 15-17"/></svg></div>
<ol>{nodes}</ol></div>
</div></div>
<div class="wrap layout"><nav aria-label="{t('Chapters','章节目录')}"><div class="kicker">{t('Reading index','阅读目录')}</div>{nav}</nav>
<main>{''.join(c[3] for c in chapters)}</main></div>
<footer class="wrap"><a href="{home}">← {t('Home','返回主页')}</a><a href="#top">{t('Back to top','回到顶部')} ↑</a></footer>
</body></html>
"""

if __name__=='__main__':
    for zh,name in enumerate(('index.html','index.zh.html')):
        (ROOT/name).write_text(render(zh),encoding='utf-8')
